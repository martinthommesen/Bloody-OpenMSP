#!/usr/bin/env bash
set +x
set -euo pipefail
umask 077
unset OPENMSP_DB OPENMSP_SECRET OPENMSP_KEYS
if [[ $# != 7 || $EUID == 0 ]]; then
    echo 'Supply verifier, installed directory, revision, staging digest, Blood version, compiler digest and unused lab path.' >&2
    exit 2
fi
verifier=$1
installed=$2
revision=$3
manifest=$4
blood=$5
compiler=$6
lab=$7
[[ $verifier == /* && $installed == /* && $lab == /* && $revision =~ ^[0-9a-f]{40}([0-9a-f]{24})?$ ]]
[[ $compiler =~ ^[0-9a-f]{64}$ && $manifest =~ ^[0-9a-f]{64}$ && $blood =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
[[ $(realpath "$installed") == "$installed" && $(realpath -m "$lab") == "$lab" && $lab != "$installed"/* ]]
mkdir -- "$lab"
bundle=$lab/bundle
trust=$lab/trust
mkdir -- "$trust" "$bundle"
keys=$(mktemp -d /dev/shm/openmsp-lab.XXXXXXXX)
trap 'rm -f -- "$keys/builder.key" "$keys/reviewer.key"; rmdir -- "$keys"' EXIT
for role in builder reviewer; do
    openssl genpkey -algorithm ML-DSA-87 -out "$keys/$role.key"
    openssl pkey -in "$keys/$role.key" -pubout -out "$trust/$role.pem"
done
printf 'lab-review\n' > "$trust/reviewer.txt"
built=$(date -u -r "$installed/openmsp" +%FT%TZ)
jq -cn --arg revision "$revision" --arg manifest "$manifest" --arg compiler "$compiler" \
    --arg blood "$blood" --arg built "$built" \
    '{source_commit:$revision,manifest_sha256:$manifest,blood:$blood,compiler_sha256:$compiler,builder:"lab-builder",built_at:$built}' \
    > "$trust/build.json"
"$verifier" emit "$installed" "$trust" > "$lab/unsigned.json"
cp -R -- "$installed" "$bundle/release"
jq -jr .sbom "$lab/unsigned.json" > "$bundle/SBOM.json"
jq -jr .provenance "$lab/unsigned.json" > "$bundle/PROVENANCE.json"
sign() {
    openssl pkeyutl -sign -rawin -inkey "$keys/$1.key" -in "$bundle/$2.json" -out "$bundle/$2.sig"
}
sign builder PROVENANCE
proof=$(sha256sum "$bundle/PROVENANCE.json" | cut -d' ' -f1)
assessed=$(date -u +%FT%TZ)
review() {
    jq -cn --arg proof "$proof" --arg at "$assessed" --arg expiry "$1" \
        '{format:"openmsp-assessment-v1",provenance_sha256:$proof,reviewer:"lab-review",
        independent:true,releasable:true,positive:true,assessed_at:$at,expires_at:$expiry,
        controls:(["storage","transport","key_custody","tenant_separation"] |
        map({scope:.,owner:("lab-"+.),evidence_at:$at,exclusions:"synthetic only; no independent assessment"}))}' \
        > "$bundle/REVIEW.json"
    sign reviewer REVIEW
}
check() {
    local name=$1 expected=$2 result=0
    "$verifier" admit "$bundle" "$trust" "$installed" > "$lab/$name.json" || result=$?
    [[ $result == "$expected" ]]
    jq -e ".evaluation_only and .installation == \"matched\" and ($3)" "$lab/$name.json" > /dev/null
    jq -c --arg trial "$name" '{trial:$trial,bundle_verified,installation,assessment_status,admitted_for_evaluation}' "$lab/$name.json"
}
reject() {
    local result=0
    "$verifier" admit "$bundle" "$trust" "$installed" > "$lab/out" 2> "$lab/err" || result=$?
    [[ $result == 1 && ! -s $lab/out && -s $lab/err ]]
    grep -Fq "$2" "$lab/err"
    printf 'Refused %s without a procurement report.\n' "$1"
}
check missing 3 '.bundle_verified and .assessment_status == "unassessed" and (.admitted_for_evaluation|not)'
expiry=$(date -u -d "$assessed + 1 second" +%FT%TZ)
review "$expiry"
sleep 1
check expired 3 '.bundle_verified and .assessment_status == "expired" and (.admitted_for_evaluation|not)'
mkdir "$lab/expired-review"
cp "$bundle/REVIEW.json" "$bundle/REVIEW.sig" "$lab/expired-review/"
review "$(date -u -d "$assessed + 1 day" +%FT%TZ)"
printf 'changed' >> "$bundle/release/openmsp"
check changed 1 '(.bundle_verified|not) and .assessment_status == "current" and (.admitted_for_evaluation|not)'
cp -- "$installed/openmsp" "$bundle/release/openmsp"
mv "$bundle/SBOM.json" "$lab/missing-sbom"
reject 'missing SBOM' 'matching SBOM'
mv "$lab/missing-sbom" "$bundle/SBOM.json"
sign reviewer PROVENANCE
reject 'untrusted builder' 'ML-DSA-87'
other=${revision%?}0
if [[ $other == "$revision" ]]; then other=${revision%?}1; fi
jq -c --arg revision "$other" '.build.source_commit=$revision' "$bundle/PROVENANCE.json" > "$lab/other.json"
mv "$lab/other.json" "$bundle/PROVENANCE.json"
sign builder PROVENANCE
reject 'different signed revision' 'matching SBOM'
jq -jr .provenance "$lab/unsigned.json" > "$bundle/PROVENANCE.json"
sign builder PROVENANCE
check intact 0 '.bundle_verified and .assessment_status == "current" and .admitted_for_evaluation'
"$verifier" inspect "$bundle" "$trust" | jq -e '.bundle_verified and .installation == "not_checked" and (.admitted_for_evaluation|not)' >/dev/null
diff -qr -- "$installed" "$bundle/release"
printf 'Synthetic only: revision=%s manifest=%s provenance=%s\n' "$revision" "$manifest" "$proof"
