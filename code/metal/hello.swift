// Compile hello.metal at run time and draw it offscreen. No Xcode project needed:
//   swiftc -O metal/hello.swift -o out/hello && out/hello languages/hello.metal out/hello_metal.raw 320 180 1.5
import Foundation
import Metal

let args = CommandLine.arguments
let source = try String(contentsOfFile: args[1], encoding: .utf8)
let width = Int(args[3])!, height = Int(args[4])!

struct Uniforms { var resolution: SIMD2<Float>; var time: Float }
var uniforms = Uniforms(resolution: [Float(width), Float(height)], time: Float(args[5])!)

let device = MTLCreateSystemDefaultDevice()!
let library = try device.makeLibrary(source: source, options: nil)   // errors carry line numbers
let pipeline = MTLRenderPipelineDescriptor()
pipeline.vertexFunction = library.makeFunction(name: "vs")
pipeline.fragmentFunction = library.makeFunction(name: "fs")
pipeline.colorAttachments[0].pixelFormat = .rgba32Float
let state = try device.makeRenderPipelineState(descriptor: pipeline)

let shape = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .rgba32Float, width: width,
                                                     height: height, mipmapped: false)
shape.usage = .renderTarget
shape.storageMode = .shared
let target = device.makeTexture(descriptor: shape)!
let pass = MTLRenderPassDescriptor()
pass.colorAttachments[0].texture = target
pass.colorAttachments[0].loadAction = .clear
pass.colorAttachments[0].storeAction = .store

let commands = device.makeCommandQueue()!.makeCommandBuffer()!
let encoder = commands.makeRenderCommandEncoder(descriptor: pass)!
encoder.setRenderPipelineState(state)
encoder.setFragmentBytes(&uniforms, length: MemoryLayout<Uniforms>.stride, index: 0)
encoder.drawPrimitives(type: .triangle, vertexStart: 0, vertexCount: 3)
encoder.endEncoding()
commands.commit()
commands.waitUntilCompleted()

var pixels = [Float](repeating: 0, count: width * height * 4)
target.getBytes(&pixels, bytesPerRow: width * 16, from: MTLRegionMake2D(0, 0, width, height), mipmapLevel: 0)
try pixels.withUnsafeBytes { Data($0) }.write(to: URL(fileURLWithPath: args[2]))
print("Metal on \(device.name): \(width)x\(height)")
