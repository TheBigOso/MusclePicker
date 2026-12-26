// GYM-370: the 3D figure closed the installed Android app.
//
// Installable Android builds run R8, which removes code it thinks nobody uses. Expo creates its screen parts by looking
// up their constructor by name, which R8 cannot see. Expo's own rule keeps that constructor only for parts built on
// ExpoView, and expo-gl's GLView (the 3D figure) is built on Android's TextureView instead. So its constructor was
// removed, and opening the Exercise page closed the app with "Didn't find a correct constructor". Expo Go does not run
// R8, so it never showed there. This keeps that constructor for every Android view, whatever it is built on.
const { withDangerousMod } = require('expo/config-plugins');
const fs = require('fs');
const path = require('path');

const RULE = `
# GYM-370 (plugins/with-3d-view-kept.js): Expo finds these constructors by name, so R8 must not remove them.
-keepclassmembers class * extends android.view.View {
  public <init>(android.content.Context, expo.modules.kotlin.AppContext);
}
`;

module.exports = function with3dViewKept(config) {
  return withDangerousMod(config, [
    'android',
    (mod) => {
      const file = path.join(mod.modRequest.platformProjectRoot, 'app', 'proguard-rules.pro');
      const now = fs.readFileSync(file, 'utf8');
      if (!now.includes('GYM-370')) fs.writeFileSync(file, now + RULE);
      return mod;
    },
  ]);
};
