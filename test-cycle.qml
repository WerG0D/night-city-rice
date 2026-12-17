import QtQuick
import "Midnight/contents/ui"
Item {
 MidnightCity {id: c; listening:false;visible:false}
 Component.onCompleted: {
   function verify(ok){if(!ok)throw Error("Takeover cycle check failed")}
   for (let i=0;i<6;i++) {
     verify(c.scene===0)
     if(i>0)verify(c.waitSeconds>=55 && c.waitSeconds<=110)
     c.advance(c.waitSeconds+.001)
     verify(c.scene===1)
     c.advance(9.95)
     verify(c.scene===1)
     c.advance(.06)
     verify(c.scene===0)
   }
   c.automatic=false
   c.advance(200)
   verify(c.scene===0)
   c.nextScene()
   verify(c.scene===1)
   Qt.quit()
 }
}
