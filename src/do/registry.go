/*
================================================================================
FILE NAME      : registry.go
PACKAGE        : main
DESCRIPTION    : Standard display registry (CRP-410): routes, artifacts, renderability and Back targets of
                 the standard displays, read from the generated export of tools.db table standard_displays
                 (LCM_Inventory/data/tools/standard_displays.json; the daemon has no SQLite driver).
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-15 00:00:00
LAST MODIFIED  : 2026-12-19 00:00:00
VERSION        : 10.2.17
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-15 - 10.2.14: CRP-410 initial: the export is re-read when its modification time changes, so a new
                      display needs no daemon restart; artifact paths are git-root relative and must stay
                      inside the git root; pages get the Back target (meta lcm-display-parent) and
                      /assets/lcm-display-nav.js injected; every display page (the home page too) gets the
                      script, a renderable display also its id (meta lcm-display-refresh-id) for the Refresh
                      button (operator live test 2026-12-18).
2026-12-19 - 10.2.15: CRP-382 S2 data_views (live display: data from the data service), renderer_path and
                      template_path; formatStale tells a format change (render) from a data change (no render).
2026-12-19 - 10.2.17: CRP-419 renderSource: source of a rendered display (render <renderer file>).
2026-12-19 - 10.2.16: CRP-382 S4 format_paths: further format sources (e.g. the module building the Tool Explorer
                      page) count for formatStale like renderer and template.
================================================================================
*/

package main

import (
	"encoding/json"
	"os"
	"path"
	"path/filepath"
	"strings"
	"sync"
	"time"
)

// displayEntry is one row of the registry export (lcm_display_registry.py load()).
type displayEntry struct {
	DisplayID       string   `json:"display_id"`
	Title           string   `json:"title"`
	ArtifactPath    string   `json:"artifact_path"`
	Routes          []string `json:"routes"`
	DisplayAliases  []string `json:"display_aliases"`
	ParentDisplayID string   `json:"parent_display_id"`
	Renderable      bool     `json:"renderable"`
	BackURL         string   `json:"back_url"`
	Subsystem       string   `json:"subsystem"`
	RendererPath    string   `json:"renderer_path"`
	TemplatePath    string   `json:"template_path"`
	DataViews       []string `json:"data_views"`
	FormatPaths     []string `json:"format_paths"`
}

type displayRegistry struct {
	Displays []displayEntry `json:"displays"`
}

var (
	registryMu      sync.Mutex
	registryCache   *displayRegistry
	registryModTime time.Time
	registryPathFn  = func() string {
		return filepath.Join(GetGitRoot(), "LCM_Inventory", "data", "tools", "standard_displays.json")
	}
)

// loadDisplayRegistry returns the registry, re-reading the export when it changed; nil when it is missing.
func loadDisplayRegistry() *displayRegistry {
	registryMu.Lock()
	defer registryMu.Unlock()
	path := registryPathFn()
	fi, err := os.Stat(path)
	if err != nil {
		return registryCache
	}
	if registryCache != nil && fi.ModTime().Equal(registryModTime) {
		return registryCache
	}
	data, err := os.ReadFile(path)
	if err != nil {
		return registryCache
	}
	var reg displayRegistry
	if err := json.Unmarshal(data, &reg); err != nil {
		return registryCache
	}
	registryCache = &reg
	registryModTime = fi.ModTime()
	return registryCache
}

// lookupDisplayByRoute finds the display served at a request path (case-insensitive).
func lookupDisplayByRoute(path string) *displayEntry {
	reg := loadDisplayRegistry()
	if reg == nil {
		return nil
	}
	p := strings.ToLower(strings.TrimRight(path, "/"))
	if p == "" {
		return nil
	}
	for i := range reg.Displays {
		for _, route := range reg.Displays[i].Routes {
			if strings.ToLower(route) == p {
				return &reg.Displays[i]
			}
		}
	}
	return nil
}

// lookupDisplayByID finds a display by id or display alias (case-insensitive).
func lookupDisplayByID(id string) *displayEntry {
	reg := loadDisplayRegistry()
	if reg == nil {
		return nil
	}
	want := strings.ToLower(id)
	for i := range reg.Displays {
		if strings.ToLower(reg.Displays[i].DisplayID) == want {
			return &reg.Displays[i]
		}
		for _, alias := range reg.Displays[i].DisplayAliases {
			if strings.ToLower(alias) == want {
				return &reg.Displays[i]
			}
		}
	}
	return nil
}

// displayArtifactFile resolves the artifact below the git root; "" when it is missing or leaves the root.
func displayArtifactFile(gitRoot string, entry *displayEntry) string {
	if entry == nil || entry.ArtifactPath == "" {
		return ""
	}
	full := filepath.Clean(filepath.Join(gitRoot, filepath.FromSlash(entry.ArtifactPath)))
	root := filepath.Clean(gitRoot) + string(os.PathSeparator)
	if !strings.HasPrefix(strings.ToLower(full), strings.ToLower(root)) {
		return ""
	}
	return full
}

// isLiveDisplay reports a display that reads its data from the data service (CRP-382 T1/T2).
func isLiveDisplay(entry *displayEntry) bool {
	return entry != nil && len(entry.DataViews) > 0
}

// formatStale reports a missing artifact or one older than its renderer or template: only a format change needs a
// render; a data change does not (CRP-382 T1).
func formatStale(gitRoot string, entry *displayEntry) bool {
	art := displayArtifactFile(gitRoot, entry)
	if art == "" {
		return true
	}
	fi, err := os.Stat(art)
	if err != nil {
		return true
	}
	sources := append([]string{entry.RendererPath, entry.TemplatePath}, entry.FormatPaths...)
	for _, rel := range sources {
		if rel == "" {
			continue
		}
		if si, err := os.Stat(filepath.Join(gitRoot, filepath.FromSlash(rel))); err == nil && si.ModTime().After(fi.ModTime()) {
			return true
		}
	}
	return false
}

// renderSource names the source of a rendered display's data: the render of its renderer (CRP-419, RULE-DSP-017).
func renderSource(entry *displayEntry) string {
	if entry == nil || entry.RendererPath == "" {
		return "render"
	}
	return "render " + path.Base(entry.RendererPath)
}

// injectDisplayNav adds the navigation script after <head>: the Back target (none for the home page) and, for a
// renderable display, its id for the Refresh button.
func injectDisplayNav(html string, entry *displayEntry) string {
	if entry == nil {
		return html
	}
	esc := strings.NewReplacer("&", "&amp;", "\"", "&quot;", "<", "&lt;", ">", "&gt;")
	tag := ""
	if entry.BackURL != "" {
		tag += "\n  <meta name=\"lcm-display-parent\" content=\"" + esc.Replace(entry.BackURL) + "\">"
	}
	if entry.Renderable {
		tag += "\n  <meta name=\"lcm-display-refresh-id\" content=\"" + esc.Replace(entry.DisplayID) + "\">"
	}
	tag += "\n  <script src=\"/assets/lcm-display-nav.js\" defer></script>"
	lower := strings.ToLower(html)
	headIdx := strings.Index(lower, "<head")
	if headIdx == -1 {
		return tag + html
	}
	closeIdx := strings.Index(html[headIdx:], ">")
	if closeIdx == -1 {
		return tag + html
	}
	pos := headIdx + closeIdx + 1
	return html[:pos] + tag + html[pos:]
}

// acceptsHTML reports a browser navigation (the home page is served at / only to browsers).
func acceptsHTML(accept string) bool {
	return strings.Contains(strings.ToLower(accept), "text/html")
}
