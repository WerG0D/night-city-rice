import QtQuick
import com.github.luisbocanegra.audiovisualizer.process
Rectangle {
    id: root
    color: "#030421"
    property bool listening: true
    property var bands: Array(16).fill(0)
    property real energy: Math.max(...bands)
    property real time: 0
    property int scene: 0
    property real phase: 0
    property real waitSeconds: 25
    property bool automatic: true
    function nextScene() {
        phase = 0
        scene = 1
    }
    function advance(dt) {
        time=(time+dt)%3600
        if (scene === 0) {
            if (automatic && (waitSeconds-=dt)<=0) nextScene()
        } else {
            phase+=dt/10
            if (phase>=1) {
                scene=0
                phase=0
                waitSeconds=55+Math.random()*55
            }
        }
    }
    property string configFile: decodeURIComponent(Qt.resolvedUrl("spectrum.conf").toString().replace(/^file:\/\//,""))
    Process {
        id: audio
        command: ["/usr/bin/cava", "-p", root.configFile]
        onStdoutChanged: {
            const values=stdout.trim().split("\n").pop().split(";")
            if (values.length < 16) return
            root.bands=values.slice(0,16).map(x=>Math.min(1,(Number(x)||0)*.014))
        }
        onStderrChanged: if(stderr) console.warn("Midnight CAVA",stderr)
    }
    Component.onCompleted: if(listening) audio.restart()
    Component.onDestruction: audio.stop()
    onListeningChanged: {
        if(listening) audio.restart()
        else { audio.stop(); bands=Array(16).fill(0) }
    }
    Timer {
        running: root.visible
        repeat: true
        interval: root.energy>.01 ? 33 : 50
        onTriggered: root.advance(interval/1000)
    }
    Image {id: base; visible:false; cache:false; source:"city.png"; smooth:false}
    Image {id: bloom; visible:false; cache:false; source:"glow.png";sourceSize: Qt.size(640,360)}
    Image {id: chars; visible:false; cache:false; source:"glyph.png"; smooth:false}
    Image {id: regions; visible:false; cache:false; source:"lights.png"; smooth:false}
    Image {id: diffuse; visible:false; cache:false; source:"neon.png";sourceSize: Qt.size(320,180)}
    Image {id: easter; visible:false; cache:false; source:"capri.png"}
    ShaderEffect {
        property variant portrait: easter
        property real eventId: root.scene
        property real eventPhase: root.phase
        property variant lights: regions
        property variant neon: diffuse
        anchors.fill: parent
        property variant city: base
        property variant glow: bloom
        property variant glyph: chars
        property real clockTime: root.time
        property vector4d low: Qt.vector4d(...root.bands.slice(0,4))
        property vector4d mid: Qt.vector4d(...root.bands.slice(4,8))
        property vector4d high: Qt.vector4d(...root.bands.slice(8,12))
        property vector4d air: Qt.vector4d(...root.bands.slice(12,16))
        fragmentShader: "city.frag.qsb"
    }
}
