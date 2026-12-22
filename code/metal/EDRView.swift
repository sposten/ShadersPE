// The parts of a Mac view that ask for extended dynamic range (EDR).
// Type-checked for the guide, not run: it needs a window and an HDR-capable display.
import AppKit
import Metal
import QuartzCore

final class EDRView: NSView {
    let device = MTLCreateSystemDefaultDevice()!

    override func makeBackingLayer() -> CALayer {
        let layer = CAMetalLayer()
        layer.device = device
        layer.pixelFormat = .rgba16Float                       // can hold values above 1
        layer.colorspace = CGColorSpace(name: CGColorSpace.extendedLinearDisplayP3)
        layer.wantsExtendedDynamicRangeContent = true
        return layer
    }

    /// How many times brighter than white the screen can go right now. It changes
    /// with the brightness setting, so read it every frame.
    var headroom: Float {
        Float(window?.screen?.maximumExtendedDynamicRangeColorComponentValue ?? 1)
    }
}
