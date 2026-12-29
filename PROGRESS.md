# Demo house: progress

Status: owner said "do what you think is best, just finish it", so the stops after steps 2 and 4 were dropped.

| Step | State |
|---|---|
| 1 Check | done |
| 2 Shell | done: `blender/shell.py`, dimensioned top view in `check/` (local) |
| 3 Objects | done: 273 items in [OBJECTS.md](OBJECTS.md): 25 measured, 237 estimated, 11 guessed |
| 4 Living room | done: rendered from five solved video cameras (731, 335, 354.5, 380, 324.5 s); lanterns, curtain heading and weave, and sofa cushions corrected after the comparison |
| 5 Other rooms | done: modelled, compared by eye with one or two frames each |
| 6 Page | done: `page/`, all 14 room spots by day and at dusk, private artifact "The Linnet house" |

## How to rebuild
Needs Blender 5.3 and a Python with numpy, scipy, pillow. `W` is any work folder.
1. `blender -b -P blender/build.py -- W/house_hi.blend` makes the full model. The same with `DETAIL=lo` in front and `W/house_lo.blend` makes the light one.
2. `blender -b W/house_lo.blend -P blender/bake.py -- W/bake` joins and unwraps it. `blender -b W/bake/bake.blend -P blender/light.py -- W/bake 4096 4 ext-day site-day gf-day ff-day` bakes the light (also `-dusk`, `-albedo`, `-normal`).
3. `python blender/views.py day dusk > W/jobs.json`, then `blender -b W/house_hi.blend -P blender/render.py -- W/pano W/jobs.json` renders the 360 images.
4. `python blender/web.py W light plan pano data objects` writes the page files and OBJECTS.md. `python blender/plan.py W out.png` draws the dimensioned plans.

`bake.py` packs its textures differently on every run, so after running it bake all four sets again; old light pictures will not fit.

Third-party files (video, drawings, frames) are not in git because this repo is public. Re-fetch them from the links below.

## Sources
| What | Where | Terms |
|---|---|---|
| Tour video, 13:14, 1080p, filmed 14 Feb 2018 | https://www.youtube.com/watch?v=h4Kds_RF6yY (Showhomesonline) -> `videos/tour-2018.mp4` | CC BY: credit required |
| Planning drawing 1:100, 8765 x 6290 mm outside | Barnsley planning ref 2017/1001 -> `plans/planning-drawing-1-100.pdf` | Builder's copyright: reference only |
| Variant with the same bedroom 1 / en-suite layout | Cherwell planning register, record 56856, image 10 -> `plans/variant-hanwell.pdf` | Same |
| Brochure room sizes (+/- 50 mm) | Ashworth Place Phase 2 brochure, p.14 | Same |

## Room sizes (from the 1:100 drawing)
Living 3.11 x 5.62 m; kitchen/dining 2.87 x 5.62; hall 1.88 x 1.68 plus stairs; utility 1.88 x 1.59; bedroom 1 3.19 x 5.62 including en-suite; bathroom 2.20 x 1.89; bedroom 2 2.57 x 3.24; bedroom 3 2.81 x 2.31.
Brochure lists bedroom 2 as 2.56 x 2.24 m but 10'6" on the same line, so 2.24 is a typo for 3.23.

## Drawing and video disagree (video followed)
1. French doors are on the rear wall of the living room, not the side.
2. Living room has an extra side window.
3. Kitchen window is on the rear wall. No windows on the kitchen/bedroom 2/bedroom 3 side.
4. WC opens from the hall. No angled cupboard or angled wall.
5. Front door has glass panels both sides, so a wider opening.
6. En-suite runs along the front of bedroom 1, with a built-in wardrobe beside it. Three front windows upstairs, not four.
7. Bedroom 1 has a rear window as well as the side one.
8. Bedroom 3 window is on the rear wall.
9. Side window of the living room sits in a projecting dark box (about 0.32 m) and is 1.22 m wide, y 2.51 to 3.73 m; the drawing has 1.98 to 3.46.
10. Garden doors are 1.46 m wide; the drawing shows about 1.8.
11. Living room doorway is about 0.13 m further back than drawn.
12. Landing rear window is wider (two lights); bathroom window about 1.16 m.

## Best frames (seconds)
Outside 33, 78.5, 22 | hall 386, 146, 156.5 | WC 131, 142, 144 | kitchen/dining 742, 746.5, 295.5 | utility 752.5, 184.5, 195 | living 731, 335, 354.5 | stairs/landing 389.5, 557.5, 566 | bedroom 1 772, 780, 573 | en-suite 776.5, 616.5, 646 | bathroom 757.5, 519.5, 512 | bedroom 2 761.5, 435, 488 | bedroom 3 767, 421, 399.5

## Weak or missing
- Never filmed: rear outside wall, the windowless side outside, loft.
- Weak: hall (presenter in nearly every frame), landing cupboard (dark), wall behind the door in bedroom 3.

## Known differences from the filmed house
- View outside the windows is plain field and trees, not the real street.
- Sofa and armchairs are cleaner and firmer than the real ones; curtains at the front window hang a little wider.
- The far side of the plot, the rear wall outside and the loft were never filmed.
- Evening light is invented: the video was shot by day.

## Rules
- Under 5 cm difference: follow the drawing and log it. Larger: follow the video and list it above.
- Every object is marked measured, estimated or guessed.
- No people, builder branding, readable signs or photos in the model or page.
