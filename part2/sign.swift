// Renders one line of text to a PNG with proper Telugu shaping, which Blender's own text lacks.
// swift sign.swift OUT.png "text" fg(hex) bg(hex) width height
import AppKit
let a=CommandLine.arguments
func col(_ h:String)->NSColor{let v=Int(h,radix:16)!;return NSColor(srgbRed:CGFloat(v>>16&255)/255,green:CGFloat(v>>8&255)/255,blue:CGFloat(v&255)/255,alpha:1)}
let w=Int(a[5])!,h=Int(a[6])!
let r=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:w,pixelsHigh:h,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:r)
col(a[4]).setFill();NSRect(x:0,y:0,width:w,height:h).fill()
var size=CGFloat(h)*0.62;var s=NSAttributedString()
repeat{s=NSAttributedString(string:a[2],attributes:[.font:NSFont(name:"TeluguSangamMN-Bold",size:size)!,.foregroundColor:col(a[3])]);size*=0.95}while s.size().width>CGFloat(w)*0.92
s.draw(at:NSPoint(x:(CGFloat(w)-s.size().width)/2,y:(CGFloat(h)-s.size().height)/2))
try! r.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:a[1]))
