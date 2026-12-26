// Transparent 1080x1920 caption cards for part 2, shaped by CoreText. usage: titles DIR en|te
import AppKit
let dir=CommandLine.arguments[1],isTe=CommandLine.arguments[2]=="te"
let te="TeluguSangamMN-Bold",small="AvenirNext-DemiBold",light="AvenirNext-Medium"
typealias L=(String,String,CGFloat,CGFloat,CGFloat)  // text, font, size, top, letter spacing
func card(_ name:String,_ lines:[L],rule:CGFloat?=nil){
  let r=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:1080,pixelsHigh:1920,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
  NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:r)
  for (text,font,size,top,kern) in lines{
    let sh=NSShadow();sh.shadowColor=NSColor.black.withAlphaComponent(0.85);sh.shadowBlurRadius=20
    let st=NSMutableParagraphStyle();st.alignment = .center
    var z=size,s=NSAttributedString()
    repeat{s=NSAttributedString(string:text,attributes:[.font:NSFont(name:font,size:z)!,.foregroundColor:NSColor(red:1,green:0.93,blue:0.76,alpha:1),.shadow:sh,.paragraphStyle:st,.kern:kern]);z*=0.96}while s.size().width>940
    let h=s.size().height
    for _ in 0..<2{s.draw(in:NSRect(x:0,y:1920-top-h,width:1080,height:h))}
  }
  if let y=rule{NSColor(red:1,green:0.93,blue:0.76,alpha:0.7).setFill();NSRect(x:480,y:1920-y,width:120,height:2).fill()}
  try! r.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:"\(dir)/\(name).png"))
}
card("hook",isTe ? [("మన కరీంనగర్‌ను ఎప్పుడైనా",te,62,1370,0),("ఇలా చూశారా?",te,84,1455,0)] : [("HAVE YOU EVER SEEN",small,46,1380,6),("KARIMNAGAR LIKE THIS?",small,62,1450,3)])
let places:[(String,String,String)]=[("raikal","రాయికల్ జలపాతం","RAIKAL WATERFALLS"),("ellandakunta","ఇల్లందకుంట రామాలయం","ELLANDAKUNTA RAMA TEMPLE"),("deerpark","జింకల పార్క్","DEER PARK"),("ittower","ఐటీ టవర్","IT TOWER"),("stadium","అంబేద్కర్ స్టేడియం","AMBEDKAR STADIUM"),("court","జిల్లా కోర్టు","DISTRICT COURT"),("mahashakti","మహాశక్తి దేవాలయం","MAHASHAKTI TEMPLE"),("university","శాతవాహన విశ్వవిద్యాలయం","SATAVAHANA UNIVERSITY"),("bavupet","బావుపేట గ్రానైట్","BAVUPET GRANITE")]
for (k,t,e) in places{card(k,[(isTe ? t : e,isTe ? te : small,isTe ? 58 : 46,1500,isTe ? 0 : 4)])}
card("end",[isTe ? ("కరీంనగర్",te,130,190,0) : ("KARIMNAGAR","Didot",118,200,6),isTe ? ("గ్రానైట్ నగరం",te,58,400,0) : ("THE CITY OF GRANITES",small,40,400,9),
  isTe ? ("తర్వాత మీ ఊరేనా?",te,72,1300,0) : ("IS YOUR TOWN NEXT?",small,58,1310,4),isTe ? ("ఊరి పేరు కామెంట్ చేయండి",te,40,1420,0) : ("COMMENT ITS NAME",light,34,1410,6),
  ("@pranay_flipside",small,44,1530,1)],rule:1505)
