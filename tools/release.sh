#!/bin/bash
#
# release.sh — build the Mac, Windows and Linux packages of Skyline Flight.
#
# Runs on a Mac. Builds the committed state of HEAD in a checkout of its own,
# so changes that are not committed never ship. The Mac app is signed and
# notarized. Nothing is published: tagging and uploading stay separate steps,
# see "Release" in README.md.
#
# Usage:
#   tools/release.sh              all three packages
#   tools/release.sh --unsigned   without the Mac package, to try a build
#                                 without Apple credentials
#
# Environment:
#   ASC_KEY_PATH     App Store Connect API key (.p8) path
#   ASC_KEY_ID       App Store Connect API key id
#   ASC_ISSUER_ID    App Store Connect issuer id
#                    All three are required unless --unsigned is given.
#   SIGN_IDENTITY    codesign identity, default
#                    "Developer ID Application: Juan Casanueva (Z3S5JK8E38)"
#   GODOT            Godot editor, default
#                    /Applications/Godot.app/Contents/MacOS/Godot
#   TEMPLATES        folder with the export templates of that Godot version,
#                    default the one the editor installs them to
#
# Output:
#   build/v<VERSION>/ with the packages and SHA256SUMS.txt, or
#   build/v<VERSION>-unsigned/ with --unsigned. It replaces an earlier build of
#   the same version, but only once every check has passed. The version comes
#   from config/version in project.godot.
#
# GitHub takes files of up to 2 GiB and the game is larger, so every package
# comes in parts. build/src keeps the checkout and its imported assets: only the
# first run has to import them all, which takes about 12 minutes. Delete it after
# removing a jet, or the textures that were taken out of that jet still ship.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="$ROOT/build"
SRC="$BUILD/src"
OUT="$BUILD/export"
GODOT="${GODOT:-/Applications/Godot.app/Contents/MacOS/Godot}"
SIGN_IDENTITY="${SIGN_IDENTITY:-Developer ID Application: Juan Casanueva (Z3S5JK8E38)}"
PART=1900m       # Below the 2 GiB that GitHub takes.
LIMIT=2147483648 # Those 2 GiB in bytes.
SPACE=30         # GB that a build needs at its peak.
[ -d "$SRC" ] || SPACE=40

fail() {
	echo "error: $*" >&2
	exit 1
}

# Godot with a home of its own, away from the settings and records of the user.
godot() {
	HOME="$BUILD/home" "$GODOT" --headless "$@"
}

plist() {
	/usr/libexec/PlistBuddy -c "Print :$2" "$1/Contents/Info.plist"
}

sha() {
	shasum -a 256 | cut -d ' ' -f 1
}

# --- inputs ---------------------------------------------------------------

SIGNED=1
[ $# -le 1 ] || fail "too many arguments; see --help"
case "${1:-}" in
"") ;;
--unsigned) SIGNED="" ;;
*)
	sed -n '3,/^$/p' "$0" | sed 's/^# \{0,1\}//'
	case "$1" in -h | --help) exit 0 ;; *) exit 1 ;; esac
	;;
esac
if [ -n "$SIGNED" ]; then
	for name in ASC_KEY_PATH ASC_KEY_ID ASC_ISSUER_ID; do
		[ -n "${!name:-}" ] || fail "$name is not set; use --unsigned to build without the Mac package"
	done
	[ -f "$ASC_KEY_PATH" ] || fail "ASC_KEY_PATH does not point to a file"
fi
[ -x "$GODOT" ] || fail "Godot not found at $GODOT; set GODOT"
[ -z "$(git -C "$ROOT" status --porcelain)" ] || echo "note: changes that are not committed are left out" >&2
COMMIT="$(git -C "$ROOT" rev-parse HEAD)"
VERSION="$(git -C "$ROOT" show HEAD:project.godot | sed -n 's/^config\/version="\(.*\)"$/\1/p')"
[ -n "$VERSION" ] || fail "project.godot has no config/version in HEAD"
TAGGED="$(git -C "$ROOT" rev-parse -q --verify "refs/tags/v$VERSION^{commit}" || true)"
[ -z "$TAGGED" ] || [ "$TAGGED" = "$COMMIT" ] || [ -z "$SIGNED" ] ||
	fail "v$VERSION is already tagged on another commit; raise config/version in project.godot"
# 4.8.stable.official.6b1d9928d -> 4.8.stable, and 4.8-stable for downloads.
ENGINE="$("$GODOT" --version | sed 's/\.official.*//')"
RELEASE="${ENGINE%.*}-${ENGINE##*.}"
TEMPLATES="${TEMPLATES:-$HOME/Library/Application Support/Godot/export_templates/$ENGINE}"
for name in linux_release.x86_64 windows_release_x86_64.exe macos.zip version.txt; do
	[ -f "$TEMPLATES/$name" ] ||
		fail "no $name in $TEMPLATES; install the export templates in the editor or set TEMPLATES"
done
[ "$(cat "$TEMPLATES/version.txt")" = "$ENGINE" ] || fail "the export templates are not for Godot $ENGINE"
TEMPLATES="$(cd "$TEMPLATES" && pwd)"
mkdir -p "$BUILD"
mkdir "$BUILD/lock" 2>/dev/null || fail "another build is running; if not, remove $BUILD/lock"
trap 'rmdir "$BUILD/lock"' EXIT
# Jobs in the background ignore Ctrl-C, so everything this script started is told to stop.
stop() {
	trap '' INT TERM
	kill -TERM 0
	wait
	exit 130
}
trap stop INT TERM
# Keeps the editor from importing what is in here.
touch "$BUILD/.gdignore"
# What a run that failed left behind.
rm -rf "${BUILD:?}/export" "${BUILD:?}/home"
[ "$(df -g "$BUILD" | awk 'NR == 2 { print $4 }')" -ge "$SPACE" ] || fail "a build needs $SPACE GB of free disk space"

NAME="Skyline-Flight-v$VERSION"
RESULT="v$VERSION"
# A trial build never takes the place of a signed one.
[ -n "$SIGNED" ] || RESULT="$RESULT-unsigned"
# The packages are made here, and replace those in RESULT at the very end.
PACKAGES="$OUT/packages"
LINUX="$OUT/linux/Skyline-Flight"
WINDOWS="$OUT/windows/Skyline-Flight"
MACOS="$OUT/macos"
APP="$MACOS/Skyline Flight.app"
EXTRA="$OUT/extra"
mkdir -p "$PACKAGES" "$LINUX" "$WINDOWS" "$MACOS" "$EXTRA/Licenses" \
	"$BUILD/home/Library/Application Support/Godot/export_templates"
ln -s "$TEMPLATES" "$BUILD/home/Library/Application Support/Godot/export_templates/$ENGINE"

# --- checkout and import --------------------------------------------------

echo "==> Skyline Flight $VERSION, commit ${COMMIT:0:7}, Godot $ENGINE"
[ -d "$SRC/.git" ] || git clone -q --no-checkout "$ROOT" "$SRC"
git -C "$SRC" fetch -q origin "$COMMIT"
git -C "$SRC" checkout -q --force --detach "$COMMIT"
# Leaves what git ignores alone: the imports and the textures taken from the jets.
git -C "$SRC" clean -qfd
echo "==> import"
# The first pass takes the textures out of the jets, the second one settles them.
for pass in 1 2; do
	godot --path "$SRC" --import >"$OUT/import$pass.log" 2>&1 || fail "the import failed; see $OUT/import$pass.log"
	! grep ERROR "$OUT/import$pass.log" || fail "the import printed errors; see $OUT/import$pass.log"
done
[ -z "$(git -C "$SRC" status --porcelain)" ] || fail "the import changed files in $SRC; commit them first"

# --- export ---------------------------------------------------------------

# export_build <preset> <target>
export_build() {
	echo "==> export $1"
	godot --path "$SRC" --export-release "$1" "$2" >"$OUT/$1.log" 2>&1 || fail "the export failed; see $OUT/$1.log"
	! grep ERROR "$OUT/$1.log" || fail "the export printed errors; see $OUT/$1.log"
	[ -e "$2" ] || fail "the export wrote nothing; see $OUT/$1.log"
}

PACK="$LINUX/Skyline-Flight.pck"
# same_pack <other pack>: compares it, and then shares the disk space of both.
same_pack() {
	cmp "$PACK" "$1" || fail "the packs differ"
	cp -c "$PACK" "$1"
}

export_build "Linux" "$LINUX/Skyline-Flight.x86_64"
export_build "Windows Desktop" "$WINDOWS/Skyline-Flight.exe"
same_pack "$WINDOWS/Skyline-Flight.pck"
if [ -n "$SIGNED" ]; then
	export_build "macOS" "$APP"
	same_pack "$APP/Contents/Resources/Skyline Flight.pck"
	for key in CFBundleShortVersionString CFBundleVersion; do
		[ "$(plist "$APP" $key)" = "$VERSION" ] || fail "the Mac app has another $key"
	done
fi

echo "==> check the pack"
# Without some of its files the game still starts, but is worse or broken.
godot --path "$SRC" -s "$SRC/tools/check_pack.gd" >"$OUT/check-source.log" 2>&1 ||
	fail "the project does not load; see $OUT/check-source.log"
(cd "$OUT" && godot --main-pack "$PACK" -s "$SRC/tools/check_pack.gd") >"$OUT/check-pack.log" 2>&1 ||
	fail "the pack does not load; see $OUT/check-pack.log"
! grep ERROR "$OUT/check-pack.log" || fail "the pack printed errors; see $OUT/check-pack.log"
for log in source pack; do
	grep '^CHECK ' "$OUT/check-$log.log" >"$OUT/check-$log.txt" || fail "no check ran; see $OUT/check-$log.log"
done
diff "$OUT/check-source.txt" "$OUT/check-pack.txt" || fail "the pack lacks something; see export_presets.cfg"

# --- companion files ------------------------------------------------------

for mark in '## Controls' '## What is simulated'; do
	grep -qx "$mark" "$SRC/README.md" || fail "README.md has no '$mark', which marks the controls"
done
{
	printf '# Skyline Flight %s controls\n\n' "$VERSION"
	# Without the pictures and the links into the repository.
	awk '/^## Controls$/ { on = 1; next } /^## What is simulated$/ { on = 0 } on' "$SRC/README.md" |
		perl -0pe 's/^\[[^\]]+\]\(docs\/[^\n]*\n+//mg; s/\[([^\]]+)\]\((?!https?:\/\/)[^)]*\)/$1/g; s/\A\s+//'
} >"$EXTRA/Controls.md"
# Every guide that credits somebody.
git -C "$SRC" grep -lIiE 'licen[cs]e|©|copyright|CC0|CC BY|attribution|credit' -- '*.md' ':!odd' ':!tests' |
	while IFS= read -r file; do
		cp "$SRC/$file" "$EXTRA/Licenses/credits-$(echo "${file%.md}" | tr / -).md"
	done
cp "$SRC/models/hangar/crew/LICENSE-Rocketbox.txt" "$SRC"/flight/campaign/screen/fonts/*-OFL.txt "$EXTRA/Licenses/"
for name in LICENSE COPYRIGHT; do
	curl -fsSL -o "$EXTRA/Licenses/Godot-$name.txt" \
		"https://raw.githubusercontent.com/godotengine/godot/$RELEASE/$name.txt"
done
for dir in "$LINUX" "$WINDOWS"; do
	cp -R "$EXTRA/" "$dir/"
done

# --- package --------------------------------------------------------------

# split_parts <package>: cuts standard input into <package>.001, .002 and so on.
split_parts() {
	local part number=1
	split -b $PART - "$1."
	for part in "$1".a?; do
		mv "$part" "$1.$(printf %03d $number)"
		number=$((number + 1))
	done
}

package_linux() {
	local package="$PACKAGES/$NAME-linux-x86_64.tar.gz"
	COPYFILE_DISABLE=1 tar --no-xattrs --uid 0 --gid 0 --uname root --gname root -C "$OUT/linux" -cf - Skyline-Flight |
		gzip | split_parts "$package"
	[ "$(cat "$package".* | tar -xzOf - Skyline-Flight/Skyline-Flight.pck | sha)" = "$SUM" ] ||
		fail "the Linux parts do not join"
	echo "==> Linux package ready"
}

package_windows() {
	local package="$PACKAGES/$NAME-windows-x86_64.zip" whole="$OUT/windows.zip"
	(cd "$OUT/windows" && zip -qrX "$whole" Skyline-Flight)
	split_parts "$package" <"$whole"
	cat "$package".* | cmp - "$whole" || fail "the Windows parts do not join"
	[ "$(unzip -p "$whole" Skyline-Flight/Skyline-Flight.pck | sha)" = "$SUM" ] || fail "the Windows package is damaged"
	rm "$whole"
	echo "==> Windows package ready"
}

# Fails unless Gatekeeper opens an app as one that Apple has notarized.
check_app() {
	local answer
	codesign --verify --strict --deep "$1"
	xcrun stapler validate -q "$1"
	answer="$(spctl -a -vv -t exec "$1" 2>&1)" || fail "Gatekeeper rejected the app: $answer"
	echo "$answer" | grep -q 'source=Notarized Developer ID' || fail "the app is not notarized: $answer"
}

package_macos() {
	local image="$OUT/macos.dmg" package="$PACKAGES/$NAME-macos-universal.dmg" mount="$OUT/mount"
	local response status try
	local credentials=(--key "$ASC_KEY_PATH" --key-id "$ASC_KEY_ID" --issuer "$ASC_ISSUER_ID")
	codesign --force --options runtime --timestamp --sign "$SIGN_IDENTITY" "$APP"
	codesign --verify --strict --deep "$APP"
	hdiutil create -quiet -volname "Skyline Flight" -srcfolder "$MACOS" -fs APFS -format ULFO "$image"
	echo "==> notarize, which takes about 10 minutes"
	# On a rejection notarytool still prints the submission id, for the log below.
	response="$(xcrun notarytool submit "$image" "${credentials[@]}" --wait --timeout 90m --output-format json)" || true
	echo "$response"
	status="$(echo "$response" | plutil -extract status raw -o - - 2>/dev/null || true)"
	if [ "$status" != Accepted ]; then
		xcrun notarytool log "$(echo "$response" | plutil -extract id raw -o - -)" "${credentials[@]}" >&2 || true
		fail "Apple did not accept the app (status: ${status:-unknown})"
	fi
	rm "$image"
	# The ticket can take a moment to reach Apple's servers.
	for try in 1 2 3 4 5; do
		[ "$try" -lt 5 ] || fail "the ticket could not be stapled"
		xcrun stapler staple -q "$APP" && break
		sleep $((try * 10))
	done
	check_app "$APP"
	cp -R "$EXTRA/" "$MACOS/"
	ln -s /Applications "$MACOS/Applications"
	hdiutil create -quiet -volname "Skyline Flight" -srcfolder "$MACOS" -fs APFS -format ULFO "$image"
	# The first part opens by itself when the others are next to it.
	hdiutil convert -quiet "$image" -format ULFO -segmentSize 2000m -o "$package"
	rm "$image"
	hdiutil attach -quiet -readonly -nobrowse -mountpoint "$mount" "$package"
	(
		trap 'hdiutil detach -quiet -force "$mount"' EXIT
		check_app "$mount/Skyline Flight.app"
		[ "$(sha <"$mount/Skyline Flight.app/Contents/Resources/Skyline Flight.pck")" = "$SUM" ] ||
			fail "the Mac package is damaged"
	)
	echo "==> Mac package ready"
}

echo "==> package"
SUM="$(sha <"$PACK")"
jobs=()
package_linux &
jobs+=($!)
package_windows &
jobs+=($!)
if [ -n "$SIGNED" ]; then
	package_macos &
	jobs+=($!)
fi
FAILED=""
for job in "${jobs[@]}"; do
	wait "$job" || FAILED=1
done
[ -z "$FAILED" ] || fail "not every package could be made"

for file in "$PACKAGES"/*; do
	[ "$(stat -f %z "$file")" -lt $LIMIT ] || fail "${file##*/} is too large for GitHub"
done
(cd "$PACKAGES" && shasum -a 256 Skyline-Flight-* >SHA256SUMS.txt && cat SHA256SUMS.txt)
rm -rf "${BUILD:?}/${RESULT:?}"
mv "$PACKAGES" "$BUILD/$RESULT"
rm -rf "${BUILD:?}/export" "${BUILD:?}/home"
echo "==> done: $BUILD/$RESULT"
