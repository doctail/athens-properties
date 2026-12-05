import {continueRender, delayRender, staticFile} from 'remotion';
import {useEffect, useState} from 'react';

// fonts + textures, loaded once per tab; each component frame waits on the same promise (canonical delayRender use)
const IMGS = ['tex/paper.png', 'tex/grain0.png', 'tex/grain1.png', 'tex/grain2.png', 'dave/side_upper.png', 'dave/head_terrified.png', 'dave/head_proud.png'];
const FONTS = [
  ['Luckiest', 'fonts/LuckiestGuy-Regular.ttf'],
  ['Marker', 'fonts/PermanentMarker-Regular.ttf'],
  ['Typewriter', 'fonts/SpecialElite-Regular.ttf'],
];
let ready: Promise<void> | null = null;
const load = () => {
  if (!ready) {
    const cap = new Promise<void>((r) => setTimeout(r, 15000));
    const all = Promise.all([
      ...FONTS.map(([name, file]) =>
        new FontFace(name, `url(${staticFile(file)})`).load().then((f) => (document as any).fonts.add(f), () => undefined),
      ),
      ...IMGS.map(
        (s) =>
          new Promise<void>((res) => {
            const i = new Image();
            i.onload = () => res();
            i.onerror = () => res();
            i.src = staticFile(s);
          }),
      ),
    ]).then(() => undefined);
    ready = Promise.race([all, cap]);
  }
  return ready;
};

export const useAssets = () => {
  const [h] = useState(() => delayRender('assets', {timeoutInMilliseconds: 60000}));
  useEffect(() => {
    load().then(() => continueRender(h));
  }, [h]);
};
