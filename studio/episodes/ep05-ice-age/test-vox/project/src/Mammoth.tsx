import React from 'react';

// Paper cut-out woolly mammoth, facing LEFT. Units ~ Dave units (ground y = 0, up negative), ~1650 tall.
// Gait is driven by distance walked (d): stance legs sweep at the walking speed (no skating), lateral sequence.
const INK = '#3A2A1E';
const L = 760; // hip to ground
const A = 0.15; // rad, half stance sweep
const DUTY = 0.72;
export const MAMMOTH_STRIDE = (2 * A * L) / DUTY; // distance per gait cycle

const Leg: React.FC<{x: number; ang: number; lift: number; far: boolean; tint?: string}> = ({x, ang, lift, far, tint}) => {
  const fill = tint || (far ? '#4E301B' : '#6A4226');
  const hair = tint || (far ? '#3E2514' : '#7E5130');
  const g = L + 40 - lift; // foot sole (leg-local y)
  return (
    <g transform={`translate(${x} ${-L - 40}) rotate(${ang}) translate(0 ${-lift * 0.6})`}>
      <path
        d={`M-140 -60 C -150 180 -136 420 -122 ${g - 70} C -126 ${g - 20} -116 ${g} -88 ${g} L 96 ${g} C 124 ${g} 130 ${g - 20} 124 ${g - 70} C 138 420 148 180 140 -60 Z`}
        fill={fill}
        stroke={tint ? 'none' : INK}
        strokeWidth={10}
        strokeLinejoin="round"
      />
      {!tint && (
        <>
          {/* shaggy hair over the knee and ankle */}
          <path d={`M-116 300 q 20 70 6 120 M -70 320 q 16 80 0 130 M -20 330 q 12 70 -4 120 M 30 320 q 14 80 0 130 M 80 300 q 16 70 4 120`} fill="none" stroke={hair} strokeWidth={14} strokeLinecap="round" />
          <path d={`M-104 ${g - 110} q 14 40 4 80 M -50 ${g - 120} q 12 46 0 90 M 4 ${g - 116} q 12 40 0 84 M 56 ${g - 120} q 12 46 0 90`} fill="none" stroke={hair} strokeWidth={12} strokeLinecap="round" />
          <path d={`M-62 ${g - 2} q 18 -24 36 0 M -12 ${g - 2} q 18 -24 36 0 M 38 ${g - 2} q 16 -22 32 0`} fill="#EFE3C8" stroke={INK} strokeWidth={6} />
        </>
      )}
    </g>
  );
};

export const Mammoth: React.FC<{
  d: number; // distance walked (units)
  liftK?: number;
  headRot?: number;
  trunkRot?: number;
  blink?: boolean;
  tint?: string; // flat silhouette colour for far herd
  seed?: number;
}> = ({d, liftK = 1, headRot = 0, trunkRot = 0, blink = false, tint, seed = 0}) => {
  const legs = [
    {x: 470, off: 0.0 + seed, far: true},
    {x: -380, off: 0.25 + seed, far: true},
    {x: 560, off: 0.5 + seed, far: false},
    {x: -290, off: 0.75 + seed, far: false},
  ];
  const ang = (o: number) => {
    let p = (d / MAMMOTH_STRIDE + o) % 1;
    if (p < 0) p += 1;
    if (p < DUTY) {
      const x = (p / DUTY) * 2 * A * L - A * L; // foot moves +x relative to body as body walks left
      return {a: -Math.atan(x / L) * (180 / Math.PI), lift: 0};
    }
    const q = (p - DUTY) / (1 - DUTY);
    const e = q * q * (3 - 2 * q);
    const x = A * L - 2 * A * L * e;
    return {a: -Math.atan(x / L) * (180 / Math.PI), lift: Math.sin(Math.PI * q) * 70 * liftK};
  };
  const bob = Math.sin(((d / MAMMOTH_STRIDE) * 4 + seed) * Math.PI * 2) * 6 * liftK;
  const body = tint || '#6E4527';
  const shade = tint || '#55331C';
  const hi = '#8C5D35';
  const st = tint ? 'none' : INK;
  return (
    <g>
      {legs.filter((l) => l.far).map((l, i) => {
        const g = ang(l.off);
        return <Leg key={'f' + i} x={l.x} ang={g.a} lift={g.lift} far tint={tint} />;
      })}
      {legs.filter((l) => !l.far).map((l, i) => {
        const g = ang(l.off);
        return <Leg key={'n' + i} x={l.x} ang={g.a} lift={g.lift} far={false} tint={tint} />;
      })}
      <g transform={`translate(0 ${bob})`}>
        {/* tail */}
        <path d="M720 -1120 C 790 -1060 810 -980 800 -900 L 830 -860 L 780 -870 L 790 -830 L 750 -880" fill={shade} stroke={st} strokeWidth={9} strokeLinejoin="round" />
        {/* body: high shoulder hump, sloping back, shaggy belly locks */}
        <path
          d="M-480 -900 C -470 -1180 -420 -1440 -260 -1540 C -120 -1610 60 -1520 240 -1430 C 440 -1340 640 -1290 740 -1080 C 800 -940 780 -790 730 -680 Q 709 -520 678 -560 Q 647 -520 616 -650 Q 585 -520 554 -560 Q 523 -520 492 -650 Q 461 -520 430 -560 Q 399 -520 368 -650 Q 337 -520 306 -560 Q 275 -520 244 -650 Q 213 -520 182 -560 Q 151 -520 120 -650 Q 89 -520 58 -560 Q 27 -520 -4 -650 Q -35 -520 -66 -560 Q -97 -520 -128 -650 Q -159 -520 -190 -560 Q -221 -520 -252 -650 Q -283 -520 -314 -560 Q -345 -520 -376 -650 Q -407 -520 -438 -560 C -520 -700 -500 -800 -480 -900 Z"
          fill={body}
          stroke={st}
          strokeWidth={11}
          strokeLinejoin="round"
        />
        {!tint && (
          <g fill="none" strokeLinecap="round">
            <path d="M-300 -1400 q 60 120 30 260 M -160 -1460 q 50 140 20 300 M -20 -1430 q 40 150 10 320 M 140 -1370 q 40 150 10 330 M 300 -1310 q 30 150 0 330 M 460 -1250 q 30 140 0 320 M 600 -1150 q 20 120 -10 280" stroke={hi} strokeWidth={12} />
            <path d="M-400 -1100 q 30 140 10 300 M -240 -1050 q 30 160 0 330 M -80 -1020 q 30 160 0 340 M 80 -980 q 30 150 0 330 M 240 -960 q 30 150 0 320 M 400 -940 q 26 150 0 300 M 560 -920 q 20 140 0 270" stroke={shade} strokeWidth={12} />
          </g>
        )}
        {/* head + trunk */}
        <g transform={`rotate(${headRot} -520 -1100)`}>
          <path
            d="M-380 -1240 C -400 -1470 -520 -1720 -700 -1700 C -860 -1680 -940 -1480 -930 -1260 C -925 -1120 -880 -1000 -800 -930 C -700 -860 -560 -880 -470 -960 C -420 -1020 -380 -1120 -380 -1240 Z"
            fill={body}
            stroke={st}
            strokeWidth={11}
            strokeLinejoin="round"
          />
          <g transform={`rotate(${trunkRot} -880 -1000)`}>
            <path
              d="M-930 -1060 C -980 -900 -990 -720 -960 -560 C -945 -470 -890 -440 -856 -480 C -830 -510 -850 -560 -870 -580 C -880 -700 -860 -860 -790 -960 Z"
              fill={body}
              stroke={st}
              strokeWidth={11}
              strokeLinejoin="round"
            />
            {!tint && <path d="M-955 -840 l 40 6 M -962 -760 l 42 4 M -960 -680 l 40 2" stroke={shade} strokeWidth={8} strokeLinecap="round" />}
          </g>
          {/* tusk */}
          <path
            d="M-790 -940 C -900 -780 -1120 -760 -1200 -940 C -1225 -1000 -1200 -1060 -1160 -1030 C -1110 -900 -950 -880 -840 -1000 Z"
            fill={tint ? tint : '#F3E8CF'}
            stroke={st}
            strokeWidth={9}
            strokeLinejoin="round"
          />
          {/* ear */}
          <path d="M-520 -1330 C -580 -1320 -600 -1220 -560 -1170 C -510 -1140 -470 -1200 -478 -1270 Z" fill={shade} stroke={st} strokeWidth={9} />
          {/* eye */}
          {!tint &&
            (blink ? (
              <path d="M-805 -1270 q 22 14 44 0" stroke={INK} strokeWidth={9} fill="none" strokeLinecap="round" />
            ) : (
              <g>
                <circle cx={-784} cy={-1272} r={17} fill="#1E140D" />
                <circle cx={-790} cy={-1278} r={5} fill="#FFF" />
              </g>
            ))}
          {/* hair tuft on the dome */}
          <path d="M-760 -1690 q -30 -50 -10 -90 M -710 -1700 q -10 -60 20 -96 M -660 -1696 q 10 -50 44 -70" fill="none" stroke={tint ? tint : INK} strokeWidth={10} strokeLinecap="round" />
          {!tint && <path d="M-640 -1600 q 40 80 20 180 M -560 -1560 q 40 90 20 200 M -480 -1480 q 30 80 10 180" fill="none" stroke={hi} strokeWidth={12} strokeLinecap="round" />}
        </g>
      </g>

    </g>
  );
};
