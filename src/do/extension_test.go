/*
================================================================================
FILE NAME      : extension_test.go
PACKAGE        : main
DESCRIPTION    : Tests of the daemon - browser extension channel (CRP-414).
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-20 00:00:00
LAST MODIFIED  : 2026-12-20 00:00:00
VERSION        : 10.2.18
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-20 - 10.2.18: CRP-414 initial tests.
================================================================================
*/

package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestActivateWithoutExtensionAnswersAtOnce(t *testing.T) {
	extensionHub = newExtHub()
	daemonPort = 9876
	rec := httptest.NewRecorder()
	req := httptest.NewRequest(http.MethodPost, "/displays/activate", strings.NewReader(`{"url":"http://127.0.0.1:9876/hub"}`))
	start := time.Now()
	handleDisplayActivate(rec, req)
	if time.Since(start) > time.Second {
		t.Fatalf("activate without extension must not wait")
	}
	var out map[string]interface{}
	if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil {
		t.Fatalf("answer not JSON: %v", err)
	}
	if out["extension"] != false || out["found"] != false {
		t.Fatalf("want extension false, found false; got %v", out)
	}
}

func TestActivateRefusesForeignURL(t *testing.T) {
	extensionHub = newExtHub()
	daemonPort = 9876
	for _, u := range []string{"https://example.com/", "http://127.0.0.1:9877/hub", "file:///C:/x.html"} {
		rec := httptest.NewRecorder()
		handleDisplayActivate(rec, httptest.NewRequest(http.MethodPost, "/displays/activate", strings.NewReader(`{"url":"`+u+`"}`)))
		if rec.Code != http.StatusBadRequest {
			t.Fatalf("%s: want 400, got %d", u, rec.Code)
		}
	}
}

func TestPollRequiresExtensionHeader(t *testing.T) {
	extensionHub = newExtHub()
	rec := httptest.NewRecorder()
	handleExtPoll(rec, httptest.NewRequest(http.MethodGet, "/ext/poll", nil))
	if rec.Code != http.StatusForbidden {
		t.Fatalf("want 403 without header, got %d", rec.Code)
	}
	if extensionHub.seen(time.Now()) {
		t.Fatalf("a poll without the header must not count as a connected extension")
	}
}

func TestActivateRoundTripThroughPoll(t *testing.T) {
	extensionHub = newExtHub()
	daemonPort = 9876
	extensionHub.touch(time.Now(), "1.0.0")
	done := make(chan map[string]interface{}, 1)
	go func() {
		rec := httptest.NewRecorder()
		handleDisplayActivate(rec, httptest.NewRequest(http.MethodPost, "/displays/activate",
			strings.NewReader(`{"url":"http://127.0.0.1:9876/hub?Item=CRP:1","waitMs":3000}`)))
		var out map[string]interface{}
		_ = json.Unmarshal(rec.Body.Bytes(), &out)
		done <- out
	}()
	// the extension's poll receives the request
	poll := httptest.NewRequest(http.MethodGet, "/ext/poll?v=1.0.0", nil)
	poll.Header.Set(extHeader, "1")
	rec := httptest.NewRecorder()
	handleExtPoll(rec, poll)
	var got extRequest
	if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil || got.URL != "http://127.0.0.1:9876/hub?Item=CRP:1" {
		t.Fatalf("poll got %q (%v)", rec.Body.String(), err)
	}
	// the next poll reports "not found" (no window lookup in the test), then times out on an empty queue
	extensionHub.deliver(got.ID, extResult{Found: false})
	select {
	case out := <-done:
		if out["extension"] != true || out["found"] != false {
			t.Fatalf("want extension true, found false; got %v", out)
		}
	case <-time.After(4 * time.Second):
		t.Fatalf("activate did not return after the result")
	}
}

func TestActivateTimesOutAndForgets(t *testing.T) {
	extensionHub = newExtHub()
	daemonPort = 9876
	extensionHub.touch(time.Now(), "")
	rec := httptest.NewRecorder()
	handleDisplayActivate(rec, httptest.NewRequest(http.MethodPost, "/displays/activate",
		strings.NewReader(`{"url":"http://127.0.0.1:9876/tools","waitMs":200}`)))
	var out map[string]interface{}
	if err := json.Unmarshal(rec.Body.Bytes(), &out); err != nil || out["timeout"] != true {
		t.Fatalf("want timeout, got %s", rec.Body.String())
	}
	if _, ok := extensionHub.take(); ok {
		t.Fatalf("a timed-out request must leave the queue")
	}
}
