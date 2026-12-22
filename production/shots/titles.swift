// Transparent 1080x1920 caption cards, shaped by CoreText.
import AppKit
let dir = CommandLine.arguments[1]
func card(_ name: String, _ lines: [(String, String, CGFloat, CGFloat, CGFloat)], rule: CGFloat? = nil) {
  let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 1080, pixelsHigh: 1920, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
  NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
  for (text, font, size, top, kern) in lines {
    let shadow = NSShadow(); shadow.shadowColor = NSColor.black.withAlphaComponent(0.75); shadow.shadowBlurRadius = 18
    let style = NSMutableParagraphStyle(); style.alignment = .center
    let attrs: [NSAttributedString.Key: Any] = [.font: NSFont(name: font, size: size)!, .foregroundColor: NSColor(red: 1, green: 0.93, blue: 0.76, alpha: 1), .shadow: shadow, .paragraphStyle: style, .kern: kern]
    let s = NSAttributedString(string: text, attributes: attrs)
    let h = s.size().height
    s.draw(in: NSRect(x: 0, y: 1920 - top - h, width: 1080, height: h))
  }
  if let y = rule {  // short hairline that sets the signature apart
    NSColor(red: 1, green: 0.93, blue: 0.76, alpha: 0.7).setFill()
    NSRect(x: 480, y: 1920 - y, width: 120, height: 2).fill()
  }
  try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(dir)/\(name).png"))
}
let big = "Didot", te = "TeluguSangamMN-Bold", small = "AvenirNext-DemiBold"
// Second argument picks the language of every card: en or te.
let isTe = CommandLine.arguments[2] == "te"
let name = isTe ? ("కరీంనగర్", te, CGFloat(130), CGFloat(200), CGFloat(0)) : ("KARIMNAGAR", big, CGFloat(118), CGFloat(210), CGFloat(6))
card("title", [name])
card("end", [name,
  isTe ? ("గ్రానైట్ నగరం", te, 60, 420, 0) : ("THE CITY OF GRANITES", small, 40, 420, 9),
  isTe ? ("రూపకల్పన", te, 30, 1558, 1) : ("CRAFTED BY", "AvenirNext-Medium", 24, 1562, 8),
  isTe ? ("ప్రణయ్ బత్తిని", te, 50, 1606, 0) : ("PRANAY BATHINI", "Didot", 46, 1606, 7)], rule: 1535)
let places = isTe
  ? ["ఎల్గండల్ కోట", "రేకుర్తి లక్ష్మీ నరసింహ\nస్వామి ఆలయం", "ఎస్.ఆర్.ఆర్. కళాశాల మైదానం", "నగునూర్ త్రికూటాలయం", "కరీంనగర్ బస్ స్టాండ్", "టవర్ సర్కిల్", "కమాన్ చౌరస్తా", "ఉజ్వల పార్క్", "లోయర్ మానేరు డ్యామ్", "మానేరు తీగల వంతెన"]
  : ["ELGANDAL FORT", "REKURTHI LAKSHMI NARASIMHA\nSWAMY TEMPLE", "SRR COLLEGE GROUND", "NAGUNUR TRIKUTA ALAYAM", "KARIMNAGAR BUS STAND", "TOWER CIRCLE", "KAMAN CIRCLE", "UJWALA PARK", "LOWER MANAIR DAM", "MANAIR CABLE BRIDGE"]
for (i, p) in places.enumerated() {  // a "\n" in a name starts a second line
  card("place\(i)", ("📍 " + p).split(separator: "\n").enumerated().map { (n, line) in (String(line), isTe ? te : small, isTe ? 46 : 40, 1490 + CGFloat(n) * 62, isTe ? 0 : 3) })
}
