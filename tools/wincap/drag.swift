// Mouse drag in screen points: drag <x0> <y0> <x1> <y1>. Used only under the shared GUI lock,
// on our own Lens Studio window, to resize dock splitters.
import CoreGraphics
import Foundation

let a = CommandLine.arguments.dropFirst().map { Double($0)! }
let p0 = CGPoint(x: a[0], y: a[1]), p1 = CGPoint(x: a[2], y: a[3])
func post(_ t: CGEventType, _ p: CGPoint) {
  CGEvent(mouseEventSource: nil, mouseType: t, mouseCursorPosition: p, mouseButton: .left)?.post(tap: .cghidEventTap)
}
post(.mouseMoved, p0); usleep(150_000)
post(.leftMouseDown, p0); usleep(150_000)
for i in 1...20 {
  let t = Double(i) / 20
  post(.leftMouseDragged, CGPoint(x: p0.x + (p1.x - p0.x) * t, y: p0.y + (p1.y - p0.y) * t)); usleep(20_000)
}
usleep(100_000)
post(.leftMouseUp, p1)
