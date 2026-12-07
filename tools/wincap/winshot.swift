// Screenshot of ONE window (owned by <pid>, largest on-screen window) via ScreenCaptureKit's
// desktopIndependentWindow filter. Nothing else on screen can appear in the image.
// usage: winshot <pid> <out.png>
import AppKit
import Foundation
import ScreenCaptureKit

let args = CommandLine.arguments
let pid = pid_t(args[1])!
let out = URL(fileURLWithPath: args[2])
let sem = DispatchSemaphore(value: 0)
_ = NSApplication.shared

Task {
  do {
    let content = try await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: true)
    let wins = content.windows.filter { $0.owningApplication?.processID == pid && $0.frame.width > 300 }
    guard let w = wins.max(by: { $0.frame.width * $0.frame.height < $1.frame.width * $1.frame.height }) else {
      print("no window for pid \(pid)"); exit(2)
    }
    let filter = SCContentFilter(desktopIndependentWindow: w)
    let cfg = SCStreamConfiguration()
    cfg.width = Int(w.frame.width * 2); cfg.height = Int(w.frame.height * 2)
    cfg.showsCursor = false
    let img = try await SCScreenshotManager.captureImage(contentFilter: filter, configuration: cfg)
    let rep = NSBitmapImageRep(cgImage: img)
    try rep.representation(using: .png, properties: [:])!.write(to: out)
    print("saved \(out.path) window '\(w.title ?? "")' \(Int(w.frame.width))x\(Int(w.frame.height))")
  } catch { print("error: \(error)"); exit(1) }
  sem.signal()
}
sem.wait()
