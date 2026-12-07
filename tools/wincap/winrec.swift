// Window-only screen recording of ONE window (the largest on-screen window owned by <pid>) via
// ScreenCaptureKit's desktopIndependentWindow filter, plus that app's audio. Nothing else on the
// screen can appear in the file. Stops after <seconds> or when <stopfile> appears.
// usage: winrec <pid> <out.mp4> <seconds> [stopfile]
import AVFoundation
import AppKit
import Foundation
import ScreenCaptureKit

let args = CommandLine.arguments
let pid = pid_t(args[1])!
let outURL = URL(fileURLWithPath: args[2])
let seconds = Double(args[3])!
let stopFile = args.count > 4 ? args[4] : nil
_ = NSApplication.shared

final class Recorder: NSObject, SCStreamOutput, SCStreamDelegate {
  let writer: AVAssetWriter
  let video: AVAssetWriterInput
  let audio: AVAssetWriterInput
  var started = false
  var frames = 0
  let q = DispatchQueue(label: "rec")

  init(url: URL, w: Int, h: Int) throws {
    try? FileManager.default.removeItem(at: url)
    writer = try AVAssetWriter(outputURL: url, fileType: .mp4)
    video = AVAssetWriterInput(mediaType: .video, outputSettings: [
      AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: w, AVVideoHeightKey: h,
      AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 16_000_000, AVVideoExpectedSourceFrameRateKey: 30],
    ])
    video.expectsMediaDataInRealTime = true
    audio = AVAssetWriterInput(mediaType: .audio, outputSettings: [
      AVFormatIDKey: kAudioFormatMPEG4AAC, AVSampleRateKey: 48000, AVNumberOfChannelsKey: 2, AVEncoderBitRateKey: 192_000,
    ])
    audio.expectsMediaDataInRealTime = true
    writer.add(video); writer.add(audio)
  }

  func stream(_ stream: SCStream, didOutputSampleBuffer sb: CMSampleBuffer, of type: SCStreamOutputType) {
    guard sb.isValid else { return }
    if type == .screen {
      // Skip idle/blank frames (status != complete).
      guard let att = CMSampleBufferGetSampleAttachmentsArray(sb, createIfNecessary: false) as? [[SCStreamFrameInfo: Any]],
            let raw = att.first?[.status] as? Int, SCFrameStatus(rawValue: raw) == .complete else { return }
      if !started {
        writer.startWriting(); writer.startSession(atSourceTime: sb.presentationTimeStamp); started = true
      }
      if video.isReadyForMoreMediaData { video.append(sb); frames += 1 }
    } else if type == .audio, started, audio.isReadyForMoreMediaData {
      audio.append(sb)
    }
  }

  func finish(_ done: @escaping () -> Void) {
    video.markAsFinished(); audio.markAsFinished()
    writer.finishWriting { done() }
  }
}

let sem = DispatchSemaphore(value: 0)
Task {
  do {
    let content = try await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: true)
    let wins = content.windows.filter { $0.owningApplication?.processID == pid && $0.frame.width > 300 }
    guard let win = wins.max(by: { $0.frame.width * $0.frame.height < $1.frame.width * $1.frame.height }) else {
      print("no window for pid \(pid)"); exit(2)
    }
    let filter = SCContentFilter(desktopIndependentWindow: win)
    let cfg = SCStreamConfiguration()
    // Even dimensions, about 1.3x the window's point size (keeps text crisp without huge files).
    let w = (Int(win.frame.width * 1.3) / 2) * 2, h = (Int(win.frame.height * 1.3) / 2) * 2
    cfg.width = w; cfg.height = h
    cfg.minimumFrameInterval = CMTime(value: 1, timescale: 30)
    cfg.showsCursor = true
    cfg.capturesAudio = true
    cfg.excludesCurrentProcessAudio = true
    cfg.sampleRate = 48000; cfg.channelCount = 2
    let rec = try Recorder(url: outURL, w: w, h: h)
    let stream = SCStream(filter: filter, configuration: cfg, delegate: rec)
    try stream.addStreamOutput(rec, type: .screen, sampleHandlerQueue: rec.q)
    try stream.addStreamOutput(rec, type: .audio, sampleHandlerQueue: rec.q)
    try await stream.startCapture()
    print("recording window '\(win.title ?? "")' \(w)x\(h) for up to \(seconds) s -> \(outURL.path)")
    let t0 = Date()
    while Date().timeIntervalSince(t0) < seconds {
      if let f = stopFile, FileManager.default.fileExists(atPath: f) { break }
      try await Task.sleep(nanoseconds: 200_000_000)
    }
    try await stream.stopCapture()
    rec.q.sync {}
    rec.finish {
      print("saved \(outURL.path) frames=\(rec.frames) secs=\(String(format: "%.1f", Date().timeIntervalSince(t0)))")
      sem.signal()
    }
  } catch { print("error: \(error)"); exit(1) }
}
sem.wait()
