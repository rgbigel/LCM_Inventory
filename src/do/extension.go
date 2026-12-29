/*
================================================================================
FILE NAME      : extension.go
PACKAGE        : main
DESCRIPTION    : Channel between the DO daemon and the LCM browser extension (CRP-414):
                 a local tool asks the daemon to bring an already open display tab to
                 the front; the extension, long-polling the daemon, activates the tab.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-20 00:00:00
LAST MODIFIED  : 2026-12-20 00:00:00
VERSION        : 10.2.18
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-20 - 10.2.18: CRP-414 initial implementation.
================================================================================
Implementation Choices (CRP-414, operator 2026-12-20: daemon endpoint):
  - POST /displays/activate {"url", "waitMs"} (local callers, e.g. Open-LcmStandardDisplay): when
    the extension polled within extSeenWindow, the request is queued and answered with the
    extension's result (found, tab title) within waitMs (default 1500 ms, at most 5000 ms); a
    found tab's window is then brought to the front by its title (WaitForWindowForeground), since
    a browser extension alone cannot raise a window over the focus-stealing guard of Windows.
    Without a recent poll the answer is {"extension": false} at once: the caller opens a new tab
    as before (never an error).
  - GET /ext/poll (extension): long-poll of up to extPollWait; reports the result of the previous
    request in its query (done, found, title) and the extension version (v); answers one request
    {"id", "url"} or 204. GET /ext/status: last poll time and version (GoodMorning).
  - The extension uses only GET with the header X-LCM-Ext: 1. GET passes guardMutations and
    requireCaller unchanged, so no exception for browser origins is needed; a foreign web page
    cannot send the custom header without a CORS preflight, which the daemon never grants, so it
    can neither read nor consume the queue.
Caveats: one queue for all polling extension instances (several browsers): a request goes to the
  first poller; the others never see it.
================================================================================
*/

package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"strconv"
	"strings"
	"sync"
	"time"
)

const (
	extHeader       = "X-LCM-Ext"
	extPollWait     = 25 * time.Second
	extSeenWindow   = 40 * time.Second
	extDefaultWait  = 1500
	extMaxWait      = 5000
	extQueueMaxSize = 16
)

type extRequest struct {
	ID  int    `json:"id"`
	URL string `json:"url"`
}

type extResult struct {
	Found bool
	Title string
}

// extHub holds the activation queue, the waiting callers and the last poll of the extension.
type extHub struct {
	mu       sync.Mutex
	nextID   int
	queue    []extRequest
	waiters  map[int]chan extResult
	notify   chan struct{}
	lastSeen time.Time
	version  string
}

var extensionHub = newExtHub()

func newExtHub() *extHub {
	return &extHub{waiters: make(map[int]chan extResult), notify: make(chan struct{}, 1)}
}

// seen reports whether the extension polled within extSeenWindow.
func (h *extHub) seen(now time.Time) bool {
	h.mu.Lock()
	defer h.mu.Unlock()
	return !h.lastSeen.IsZero() && now.Sub(h.lastSeen) <= extSeenWindow
}

// touch records a poll of the extension.
func (h *extHub) touch(now time.Time, version string) {
	h.mu.Lock()
	defer h.mu.Unlock()
	h.lastSeen = now
	if version != "" {
		h.version = version
	}
}

// enqueue adds an activation request and returns its id and the channel for its result.
func (h *extHub) enqueue(target string) (int, chan extResult, error) {
	h.mu.Lock()
	defer h.mu.Unlock()
	if len(h.queue) >= extQueueMaxSize {
		return 0, nil, fmt.Errorf("activation queue full (%d)", extQueueMaxSize)
	}
	h.nextID++
	id := h.nextID
	ch := make(chan extResult, 1)
	h.queue = append(h.queue, extRequest{ID: id, URL: target})
	h.waiters[id] = ch
	select {
	case h.notify <- struct{}{}:
	default:
	}
	return id, ch, nil
}

// forget drops a request that timed out (queued or already handed out).
func (h *extHub) forget(id int) {
	h.mu.Lock()
	defer h.mu.Unlock()
	delete(h.waiters, id)
	for i := range h.queue {
		if h.queue[i].ID == id {
			h.queue = append(h.queue[:i], h.queue[i+1:]...)
			break
		}
	}
}

// take removes and returns the oldest queued request.
func (h *extHub) take() (extRequest, bool) {
	h.mu.Lock()
	defer h.mu.Unlock()
	if len(h.queue) == 0 {
		return extRequest{}, false
	}
	req := h.queue[0]
	h.queue = h.queue[1:]
	return req, true
}

// deliver hands the extension's result to the waiting caller (ignored when it timed out).
func (h *extHub) deliver(id int, res extResult) {
	h.mu.Lock()
	ch, ok := h.waiters[id]
	delete(h.waiters, id)
	h.mu.Unlock()
	if ok {
		ch <- res
	}
}

// isDisplayURL accepts only http URLs of the daemon itself (127.0.0.1 / localhost on its port).
func isDisplayURL(raw string, port int) bool {
	u, err := url.Parse(raw)
	if err != nil || u.Scheme != "http" {
		return false
	}
	host := strings.ToLower(u.Host)
	return host == fmt.Sprintf("127.0.0.1:%d", port) || host == fmt.Sprintf("localhost:%d", port)
}

// handleExtPoll serves the extension's long-poll (GET /ext/poll).
func handleExtPoll(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	if r.Header.Get(extHeader) != "1" {
		writeJSON(w, http.StatusForbidden, map[string]string{"error": "CRP-414: extension header missing"})
		return
	}
	q := r.URL.Query()
	extensionHub.touch(time.Now(), q.Get("v"))
	if done, err := strconv.Atoi(q.Get("done")); err == nil && done > 0 {
		extensionHub.deliver(done, extResult{Found: q.Get("found") == "1", Title: q.Get("title")})
	}
	deadline := time.NewTimer(extPollWait)
	defer deadline.Stop()
	for {
		if req, ok := extensionHub.take(); ok {
			writeJSON(w, http.StatusOK, req)
			return
		}
		select {
		case <-extensionHub.notify:
		case <-deadline.C:
			extensionHub.touch(time.Now(), "")
			w.WriteHeader(http.StatusNoContent)
			return
		case <-r.Context().Done():
			return
		}
	}
}

// handleExtStatus reports the last poll of the extension (GET /ext/status).
func handleExtStatus(w http.ResponseWriter, r *http.Request) {
	extensionHub.mu.Lock()
	last, version := extensionHub.lastSeen, extensionHub.version
	extensionHub.mu.Unlock()
	lastText := ""
	if !last.IsZero() {
		lastText = last.Format("2006-01-02 15:04:05")
	}
	writeJSON(w, http.StatusOK, map[string]interface{}{
		"connected": extensionHub.seen(time.Now()),
		"lastPoll":  lastText,
		"version":   version,
	})
}

type activateRequest struct {
	URL    string `json:"url"`
	WaitMs int    `json:"waitMs"`
}

// handleDisplayActivate asks the extension to bring an open display tab to the front (POST /displays/activate).
func handleDisplayActivate(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	body, err := io.ReadAll(io.LimitReader(r.Body, 64*1024))
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body: " + err.Error()})
		return
	}
	var req activateRequest
	if err := json.Unmarshal(body, &req); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Invalid JSON: " + err.Error()})
		return
	}
	if !isDisplayURL(req.URL, daemonPort) {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "CRP-414: url must be a display URL of the daemon"})
		return
	}
	if !extensionHub.seen(time.Now()) {
		writeJSON(w, http.StatusOK, map[string]interface{}{"extension": false, "found": false})
		return
	}
	waitMs := req.WaitMs
	if waitMs <= 0 {
		waitMs = extDefaultWait
	} else if waitMs > extMaxWait {
		waitMs = extMaxWait
	}
	id, ch, err := extensionHub.enqueue(req.URL)
	if err != nil {
		writeJSON(w, http.StatusServiceUnavailable, map[string]interface{}{"extension": true, "found": false, "error": err.Error()})
		return
	}
	timer := time.NewTimer(time.Duration(waitMs) * time.Millisecond)
	defer timer.Stop()
	select {
	case res := <-ch:
		active := false
		if res.Found && res.Title != "" {
			_, active = WaitForWindowForeground(res.Title, 1500)
		}
		writeJSON(w, http.StatusOK, map[string]interface{}{"extension": true, "found": res.Found, "title": res.Title, "active": active})
	case <-timer.C:
		extensionHub.forget(id)
		writeJSON(w, http.StatusOK, map[string]interface{}{"extension": true, "found": false, "timeout": true})
	case <-r.Context().Done():
		extensionHub.forget(id)
	}
}
