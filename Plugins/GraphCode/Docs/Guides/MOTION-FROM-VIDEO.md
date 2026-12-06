# Motion from video: not in this release

Reading a clip off a video or off still pictures is **not in this release**: the scripts that find the joints in frames, rebuild
them in 3D and fit the rig are not shipped. Do not offer the user a video or a picture route. Author the motion from poses
([GCMOVE.md](GCMOVE.md)), or import a motion-capture clip and use it as below.

To start from a prompt, or to generate motion between your own Move poses, use [Generated motion](GENERATED-MOTION.md).

What ships: drawing every bone on a render (`gc_render` with `highlights` of `type:"bones"`), exporting a clip as glTF, importing a glTF
clip onto a skeleton (`gc_import`), and using the imported clip like any built clip.

## The rules for a measured or imported take

1. **Measured motion enters as an asset, never as numbers typed into a `.gcmove`.** Never compute a place, a facing or
   a joint angle outside the tool and paste it in ([GCMOVE.md](GCMOVE.md)). A take is imported as a clip on the
   skeleton, like a motion-capture take.
2. **A take of another body carries its path and its contacts, not its angles.** Where the body is (height, pitch) and
   when and where each foot touches (as a share of leg length) carry over, and the legs are solved to reach them. A real
   cat's joint angles put on a sculpt with other proportions curled its legs and dropped its chest 7 cm. A take of the
   character itself (a video made from its own render) applies as it is.

## Using the clip

- Play it as it is, through an AnimBP, a montage or Sequencer.
- **Or key a `.gcmove` from it, and let GraphCode finish it.** `pose(source=<the take>, at=frame(7))` is the take's pose at
  that moment (`at=` takes a fraction of the clip, `frame(n)` or seconds, `0.9s`; without it, the clip's last frame), and
  `bones=` takes only some bones (`gc_describe kind:"move" block:"poses"`). Keyed this way, a take gets everything a
  `.gcmove` key gets: each foot down at that moment planted (held on its print, rolling, no slide), the body carried by
  the planted feet at a `travel(root, velocity=)` speed, the rig's joint limits held between keys, and, on a character
  with hull bodies (`physics_asset() [bodies=hull]` in its rig's build), `collision(self)`; the floor is the plants'
  (a paw's hull stands proud of its skin, so a floor listed in `collision()` meets every planted paw). `balance()` suits a
  take of a stance, a reach or a landing; a walk is held up by moving, and balance refuses the moments only two feet on
  one side are down. Take the take in place (its root at rest) as the source of keys: the travel moves the body.
- **The moments come from the take, not from typing.** The take's report says when each foot lands, which feet are down
  then (about to lift first, the one carrying the body last), and the travel speed that keeps its timing. Key the
  landings and GraphCode draws the motion between (cleaner and editable; the swing paths are GraphCode's), or key a
  moment every few frames and the take's own motion is kept, its contacts held by GraphCode.
