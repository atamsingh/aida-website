# AIDA visual style

The starting point for every AIDA image: Google Business Profile covers, sector page
heroes, social posts and any blog cover image. Charts and diagrams in blog posts are a
separate system (see `posts/_WEEKLY.md`, section 6a) and do not follow this file.

## The idea: real meets future

- One familiar, slightly worn office object, centred: a Rolodex, an index-card drawer,
  a ledger, tied case files, a ring of keys, a clipboard, a rubber stamp.
- Part of it stays real (wood, paper, brass, cardboard). The rest turns into a smooth
  iridescent holographic finish that shifts between electric blue, violet and coral.
- AI first, then data. The AI picks out one clear item: a card rising out of the
  drawer, a page lifting out of the ledger, one key swinging free, glowing coral in a
  beam of light. That one item is the focal point.
- The future side fits the industry shown. A law image picks out the key file, an
  accounting image the page that matters, property management the right key.
- Simpler on the future side. The old side is busy: more items, mess, clutter. The
  holographic side has fewer items, more empty space and one clear choice, so the eye
  relaxes there. People should feel that work gets simpler, not just newer.

## Why it looks this way

- Make people feel the value; don't show the process. No flowcharts, pipelines or
  "data in, insight out" pictures.
- Cool matters, because this is new technology.
- Vivid means contrast, brightness and pop: saturated colour against a calm background.
- Match intensity to the idea:

  | The idea is | Use |
  |---|---|
  | Simple and familiar | very intense visuals |
  | Complex and familiar | very simple visuals |
  | Simple and new | somewhat simple visuals |
  | Complex and new | somewhat intense visuals |

  For our buyers, data and AI work is complex and new, so images are somewhat intense:
  one bold subject, strong colour, nothing else competing.

## Look

- Background: light, warm off-white or the site's cream (`#f6f3ea`), seamless, with a
  soft shadow under the object. The light background gives the holographic colours and
  the worn materials the most contrast.
- Colour: brand blue (`#2e9fd8`), violet and coral in the holographic finish; navy
  (`#23284f`) for text.
- Editorial studio lighting: crisp, tactile, art-directed. It should look designed,
  not like a stock photo and not like a fake photograph of a real place.
- One subject, centred, lots of empty space, readable as a 400px thumbnail.

## Words and logo

- As few words as possible: the AIDA logo, "Data & AI consulting" and the cities.
- Always add text and the logo afterwards, on top of the image (HTML/CSS with the site
  fonts, Fraunces and Inter). Never let the image model draw letters, numbers or logos.
- On a light background, use navy text, or a solid navy band with cream text if the
  image is busy at the bottom. Keep the city line large enough to read as a thumbnail.

## Avoid

Brains, robots, falling code, binary, circuit boards, glowing data streams, screens or
monitors with content, generated faces or people, stock-photo calm, fake "real" photos,
real brand logos, and readable text inside the generated image.

## Specs

- Covers: 16:9, 2560x1440, JPG or PNG, under 5 MB.
- Keep the subject and all text inside the centre square: Google and social sites crop
  covers differently on phones and desktop.
- Check every image at full size (stray text, artefacts) and as a 400px thumbnail
  (one clear focal point, legible words).

## Reference images

The approved references are the "round8-light" set: a generic cover plus accounting, law,
property management, clinics and immigration, on cream with the navy text band. The
round 7 index-card drawer (holographic) shows the original idea on a dark background.
They are kept outside this repository, in Atam's `aida-gbp-cover` folder, and are not
published.

## Prompt starting point

> Bold, art-directed editorial studio still life. One familiar, slightly worn office
> object, centred, on a seamless warm off-white background with a soft shadow. Part of it
> is exactly as it is today, worn and real; the rest has become a smooth iridescent
> holographic finish shifting between electric blue, violet and coral. The real side is
> busy and cluttered; the holographic side is simpler, with fewer items and more space.
> AI at work: one single item rises out, glowing coral in a beam of light, picked out as
> the one right answer. Vivid, high contrast, clean and futuristic, readable as a
> thumbnail. No text, letters, numbers, logos, screens, robots, brains, people or faces.
