ASSET      OM_OldMan (Assets/Models/old_man.glb)
CATEGORY   character / biped, elderly blind-wrapped road-side figure
VIEWS      1 image, full body, eye-level front three-quarter (~10 deg, subject turned slightly to his left),
           phone-camera perspective ~35 mm, subject fills 94 % of the 552x698 crop, ground line at y=690
SCALE      1.70 m to top of hair (stooped old man). Pixel scale 657 px = 1.70 m -> 386 px/m
PROPORTIONS (from ref_full.png, px -> m at 1.70 m, figure 657 px)
           head top->chin 119 px = 0.31 m (18 % H, stylised large read) -> model chin 1.42, hair top 1.71
           eyes 9.4 % below top (z 1.545) | shoulder outer width 225 px = 0.58 m incl. loose sleeves -> 0.50 m
           jacket hem at 53 % from top (z 0.80 -> 0.75 incl. ragged) | trouser hem 86 % (z 0.30)
           ankle->ground 0.30 m | cane top (hand) at z 0.86, shaft ground contact beside right foot
SILHOUETTE boxy hip-length jacket flaring to ragged hem, wide cropped patched trousers, thin bare calves/feet,
           wrapped headband with hanging tail over right ear, cane with curved hook top in right hand, stooped shoulders
PARTS      jacket body (loft), collar band, placket + 7 buttons, chest pocket, 2 seam ribbons, 2 sleeves + cuffs,
           2 hands (fingers), neck, 2 trousers legs (ragged hem), 4 patches, hips, 2 calves, 2 feet + toes,
           cane (bamboo nodes + hook handle), head (separate object 'Head', pivot at neck): skull/face loft,
           brow, sockets, rolled-up eyeballs, lids, nose, alae, cheekbones, hollows, nasolabial folds,
           lips, open mouth, teeth, chin, ears, forehead/frown wrinkles, headband cap + 2 rolls + knot + 2 tails,
           grey hair strands
MATERIALS  skin weathered tan sRGB (0.56,0.44,0.35) rough .85 | jacket khaki linen (0.60,0.55,0.43) rough .95 stained
           trousers dark olive-brown (0.20,0.19,0.16) | patches grey-khaki (0.45,0.42,0.34)
           headband dirty cream (0.75,0.70,0.60) | hair grey (0.55,0.55,0.53) | cane amber bamboo (0.60,0.42,0.20)
           teeth yellowed (0.62,0.54,0.36) | mouth dark red-brown
ARTICULATION Head node rotates about neck pivot (0, 1.44, -0.018 Godot) for road.gd tracking; Body static
INFERRED   back of jacket (plain, sash-less), back of trousers, back of head/hair, left-hand finger pose,
           exact cane length (0.86 m), shoes absent (barefoot), colour values read by eye from the photo
TARGET     Godot 4.8 GL Compatibility, GLB, ~40k tris, first-person night ride at 3-15 m, head close-up at 0.45 m
