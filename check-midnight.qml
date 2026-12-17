import QtQuick
import "Midnight/contents/ui"
Window {
 visible:true; width:2560;height:1440; opacity:0;flags:Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus | Qt.BypassWindowManagerHint
 MidnightCity {id: test;anchors.fill:parent}
 Timer{interval:1300;running:true;onTriggered:test.grabToImage(r=>{console.log(r.saveToFile("Midnight.png"));Qt.quit()})}
}
