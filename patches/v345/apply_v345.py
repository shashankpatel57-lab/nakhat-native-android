from pathlib import Path
import re

# Build / dependencies / R8
p = Path("app/build.gradle")
s = p.read_text()
s = re.sub(r"versionCode\s+\d+", "versionCode 345", s)
s = re.sub(r"versionName\s+'[^']+'", "versionName '3.4.5-play-optimization'", s)
s = re.sub(r"applicationId\s+'[^']+'", "applicationId 'com.nakhatbyjanhvi.app'", s)
s = s.replace("implementation 'androidx.appcompat:appcompat:1.7.1'",
              "implementation 'androidx.appcompat:appcompat:1.8.0'")
if "androidx.activity:activity:" not in s:
    s = s.replace("implementation 'androidx.appcompat:appcompat:1.8.0'",
                  "implementation 'androidx.appcompat:appcompat:1.8.0'\n    implementation 'androidx.activity:activity:1.13.0'")
s = s.replace("minifyEnabled false", "minifyEnabled true\n            shrinkResources true")
p.write_text(s)

# Main shell: modern edge-to-edge API.
p = Path("app/src/main/java/in/nakhat/app/MainActivity.java")
s = p.read_text()
s = s.replace("import androidx.core.view.WindowCompat;", "import androidx.activity.EdgeToEdge;")
old = """    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);"""
new = """    @Override protected void onCreate(Bundle b) {
        EdgeToEdge.enable(this);
        super.onCreate(b);"""
if old not in s:
    raise SystemExit("MainActivity edge-to-edge block not found")
p.write_text(s.replace(old, new))

# Secondary activities: modern edge-to-edge API.
p = Path("app/src/main/java/in/nakhat/app/ui/InsetActivity.java")
s = p.read_text()
s = s.replace("import androidx.core.view.WindowCompat;", "import androidx.activity.EdgeToEdge;")
old = """    @Override public void setContentView(View content) {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);"""
new = """    @Override public void setContentView(View content) {
        EdgeToEdge.enable(this);"""
if old not in s:
    raise SystemExit("InsetActivity edge-to-edge block not found")
p.write_text(s.replace(old, new))

# Adaptive large-screen manifest.
p = Path("app/src/main/AndroidManifest.xml")
s = p.read_text()
if "android:resizeableActivity=" not in s:
    s = s.replace('android:allowBackup="false"',
                  'android:allowBackup="false"\n        android:resizeableActivity="true"')
s = re.sub(r'\s+android:screenOrientation="[^"]*"', "", s)
s = re.sub(r'\s+android:maxAspectRatio="[^"]*"', "", s)
s = re.sub(r'\s+android:minAspectRatio="[^"]*"', "", s)
p.write_text(s)

# Remove deprecated forced system-bar background colours.
p = Path("app/src/main/res/values/styles.xml")
s = p.read_text()
s = re.sub(r'\s*<item name="android:statusBarColor">.*?</item>\s*', "\n", s)
s = re.sub(r'\s*<item name="android:navigationBarColor">.*?</item>\s*', "\n", s)
p.write_text(s)

# Explicit full-mode R8 on current AGP.
p = Path("gradle.properties")
s = p.read_text() if p.exists() else ""
if "android.enableR8.fullMode=" not in s:
    s += "\nandroid.enableR8.fullMode=true\n"
p.write_text(s)

checks = {
    "versionCode 345": Path("app/build.gradle").read_text(),
    "versionName '3.4.5-play-optimization'": Path("app/build.gradle").read_text(),
    "minifyEnabled true": Path("app/build.gradle").read_text(),
    "shrinkResources true": Path("app/build.gradle").read_text(),
    "androidx.activity:activity:1.13.0": Path("app/build.gradle").read_text(),
    "EdgeToEdge.enable(this)": Path("app/src/main/java/in/nakhat/app/MainActivity.java").read_text(),
    'android:resizeableActivity="true"': Path("app/src/main/AndroidManifest.xml").read_text(),
}
for needle, haystack in checks.items():
    if needle not in haystack:
        raise SystemExit("Missing expected patch: " + needle)

for banned, path in [
    ("WindowCompat.setDecorFitsSystemWindows", "app/src/main/java/in/nakhat/app/MainActivity.java"),
    ("WindowCompat.setDecorFitsSystemWindows", "app/src/main/java/in/nakhat/app/ui/InsetActivity.java"),
    ("android:statusBarColor", "app/src/main/res/values/styles.xml"),
    ("android:navigationBarColor", "app/src/main/res/values/styles.xml"),
]:
    if banned in Path(path).read_text():
        raise SystemExit("Deprecated pattern remains: " + banned)
