# DTN x Snowy Spirit

An independent Forge 1.20.1 compatibility addon authored by AggelosDaldon.
It integrates Doggy Talents Next's Dog entity (including Better Dogs models)
with the existing Snowy Spirit sled; neither original mod is redistributed.

## Version 0.3.3 (Rocky remodel and smoother sled gait)

Rocky's head was rebuilt from the owner's photographs with a longer tapered
scruffy muzzle, a subtle gray forehead streak, beige cheeks and brows,
dark floppy ears and small two-pixel eyes. Leon's design is unchanged.
The client sled gait now filters measured displacement, ignores teleport-sized
jumps, limits the cadence to approximately 2.42 full stride cycles per second
at 20 TPS, and blends four-beat walking and diagonal trotting with restrained
leg swing. Rocky and Leon additionally use small vertical paw-lift offsets.
Normal DTN locomotion and resting animations remain native. No sled physics
or save identifiers changed. At unrealistic sled speeds, animation cadence is
intentionally capped instead of attempting exact ground-distance matching.

## Version 0.3.2 (simple eyes)

Replaced the stylized eyes with a minimal two-pixel horizontal pattern:
one pale outer pixel and one dark inner pixel per eye. No extra highlights,
colored iris, visible eye rims or changes to the rest of the design.

## Version 0.3.1 (expressive eyes)

Rocky and Leon now have mirrored, near-black pupils and visible ivory sclera
on the outer/lower edge, inspired by the requested reference style. The eyes
use an alpha-cutout shallow face rather than projecting solid eye cubes.
Their collar shells are fitted more closely to the neck. Existing coat,
limb, ear, jaw, sled and skin identifiers are preserved. No new dependencies.

## Version 0.3.0 (fitted collars, sled gait & mouth animations)

The earlier appearance improvements are included. Added breed-fitted
open-ended collar overlay shells with separate transparent masks, preserving
DTN's normal accessory-world rendering and dye tint. Some patterned collar
textures are simplified to a plain band for these two original skins.
Client gait now accumulates actual horizontal sled displacement each tick and
uses a distance-driven diagonal trot for the actual DTN puller; idle fades out.
Rocky and Leon have independently articulated lower jaws and visible tongues
during selected animations (stretch/yawn-like opening, howl, play, greeting,
and panting when pulling). Rocky's paws were tapered and given distinct toes.
A bind-pose coplanar-face scan offsets overlapping exterior faces to reduce
z-fighting. No other mobs are affected by the mouth or collar changes.

## Appearance refinement (included in 0.3.0)

Rocky's face was reshaped with a flat crown, tapered cheeks, narrower
ears and muzzle, and more subdued gray/tan facial markings. The lateral
body fur now uses the same charcoal palette as the back. Both sets of
eyes are smaller, seated into the skull, and retain a restrained
off-white reflection. Leon's body, head, neck, ears and coat are unchanged
apart from his eyes. The DTN dependency remains mandatory in this release.

## Version 0.2.2 (head and neck proportions)

Added off-white eye highlights to both original dogs. Rocky's head is
narrower and vertically longer, with a longer tapered muzzle and tighter
hanging ears. Leon's skull is raised and advanced, with an articulated
tapered neck blending into the shoulder. Both retain their original
named bones and skin IDs. Head and jaw positions were adjusted only as
needed for the new geometry; body, limb and tail articulation are unchanged.

## Version 0.2.1 (resource pack fix & appearance refinement)

Added Forge/Minecraft 1.20.1 pack metadata at the JAR root to fix the
"failed to load a valid ResourcePackInfo" warning reported for 0.2.0.
Refined Rocky's narrower, tuft-free head, tapered ears, muzzle and dark
charcoal/tan coloring; improved both dogs' shallow brown eyes with a
small reflection and richer coat palettes. The same skin/model IDs and
named articulation hierarchy are retained.

## Version 0.2.0 (Rocky & Leon)
 
Two original dog appearances based on the owner's reference photographs: Rocky
(shaggy charcoal, beige and grey, with a larger build), and Leon (golden tan,
with light muzzle, chest and paws). Select them in DTN's skin/style selector.
They are additional appearances for the existing DTN dog entity, not new mobs.
Their standard DTN bone rig includes all mandatory body, tail, leg and head
parts, movable ears and separate upper/lower muzzle pieces. The original DTN
animation system remains in charge. The asset generator is in
`tools/create_dogs.py` (requires Pillow); the generated resources are committed.

## Version 0.1.1 (crash fix)

Fixed the 0.1.0 startup error from Mixin incorrectly parsing the renderer method name beginning with L as a class descriptor. The renderer hook targets the unique method by name and is optional if another renderer mod removes the invocation.

Required:
- Minecraft 1.20.1, Forge 47.x, Java 17
- Doggy Talents Next 1.19.3
- Snowy Spirit 1.20-3.0.12 and its Moonlight Library dependency

Better Dogs for DTN is optional. Its models use the same DTN entity and do not
need their own integration. Put the addon and dependencies on the client and
dedicated server.

### How to use
1. Train/tame a DTN dog and stand it up.
2. Use a vanilla lead on the dog (only the owner can leash it).
3. While holding that dog's lead, right-click a Snowy Spirit sled nearby; then
   right-click the sled to ride normally.
4. To unhitch, get off the sled, then sneak + right-click the attached dog with
   an empty hand as its owner.

This retains Snowy Spirit's own sled physics, one-puller limit, size checks,
rope, indexing and saving. It restores the disabled vanilla leash methods,
permits DTN mount authorization specifically for sleds, clears the resting
state upon hitching and redirects the custom DTN renderer's seated-rider
check for the actual puller. It does not change vanilla wolves, other
vehicles or additional breeds.

## Build
Use Python 3 and a Java 17+ JDK:
```sh
python3 build.py
```
Output: `build/libs/DTNxSnowySpirit-1.20.1-0.3.8.jar`.

Sources use Forge 1.20.1 production (SRG) method names. The build compiles
against minimal compile-only API contracts, which are excluded from the JAR.
The contracts were checked against the supplied mod binaries and 1.20.1
mappings. No original mod classes or assets are copied into the addon.

## Verification
- Compiled Java 17 class files, checked target method names/descriptors against
  the two supplied mod JARs, verified packaged metadata and archive integrity.
- A full Forge client/dedicated-server launch was not available at build time.
  Treat 0.3.8 as a test release: confirm hitching, detach/re-hitch, walk
  animation at speed, ownership checks, world reload and server tracking.
- If a dog is too large, Snowy Spirit's existing max_sled_puller_size config
  still applies; default 1.25 blocks.

User-provided 0.2.0 logs show Minecraft reached startup, but the addon resource pack was skipped because of missing metadata. The 0.2.1 resource fix and 0.3.0 revised assets, collar and animation hooks still require a game test.

### 0.3.4 — universal DTN sled gait
- Reduced sustained maximum cadence from 2.42 to 1.59 full cycles/sec, smaller swing amplitude and softer transitions.
- A conservative paw lift is now applied to every DTN model, including installed custom breeds, only while attached as the actual puller. Native non-sled animations remain unchanged.

### 0.3.5 — Rocky shape refinement and sled tail motion
- Rocky: lower, wider skull, approximately 29% shorter nose projection, outward-angled tapered floppy ears. The established coat palette, body, legs, collar and eye style stay intact.
- All DTN pullers: tail sway now uses an independent age-driven clock (including when stationary and hitched), increasing gently with sled speed without changing the existing gait.
- Leon geometry and textures are byte-identical to 0.3.4.

### 0.3.6 — lifted tail carriage
- Sled-pulling DTN dogs now raise the tail toward a natural rearward angle before wagging, including the default rig. Existing Rocky and Leon geometry is unchanged.

### 0.3.7 — Rocky and Leon match the wolf tail posture
- DTN normalizes the tail root initial rotation. Both custom dogs now target the default wolf's final rearward angle (about 63° from vertical), with the existing smooth side-to-side wag and gentle pitch motion while hitched.
- Other breeds, models, textures, and non-sled animations unchanged.

### 0.3.8 — clean talent visuals
- Hide the four automatic DTN talent equipment layers for every DTN dog: Fisher Dog's hat, Pack Puppy's backpack, Rescue Dog's rescue box and Doggy Torch's torch.
- Rendering only: talent levels, abilities, inventory, stored settings and manually equipped accessories (including Rocky and Leon's fitted collars) are unchanged.
- The hooked render descriptors were verified against Doggy Talents Next 1.19.3. Built-in per-talent render options are overridden visually while this addon is installed.
