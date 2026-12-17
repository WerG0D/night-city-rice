import QtQuick
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
WallpaperItem {
    MidnightCity { id: city; anchors.fill: parent }
    contextualActions: [
        PlasmaCore.Action {
            text: "Night City — Trigger Capri"
            icon.name: "media-skip-forward"
            onTriggered: city.nextScene()
        },
        PlasmaCore.Action {
            text: city.automatic ? "Pause Capri takeovers" : "Resume Capri takeovers"
            icon.name: "media-playback-pause"
            onTriggered: city.automatic = !city.automatic
        },
        PlasmaCore.Action {
            text: city.listening ? "Disable audio response" : "Enable audio response"
            icon.name: "audio-volume-high"
            onTriggered: city.listening = !city.listening
        }
    ]
}
