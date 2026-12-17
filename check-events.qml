import QtQuick
import "Midnight/contents/ui"
Window {
 visible:true; width:2560;height:1440; opacity:0;flags:Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus | Qt.BypassWindowManagerHint
 MidnightCity {id: test;listening:false;anchors.fill:parent}
 Timer {id: run; interval:400;running:true;onTriggered:{
    test.nextScene(); test.phase=.49; test.bands=Array(16).fill(.68);grab.start()
 }}
 Timer {id:grab;interval:220;onTriggered:test.grabToImage(r=>{
    r.saveToFile("Capri.png");Qt.quit()
 })}
}
