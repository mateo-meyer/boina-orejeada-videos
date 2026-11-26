// RAÍCES · Día del Mate: video hablado a cámara 9:16.
// Basado en Tradicion: tomas con su audio, subtítulos palabra por palabra debajo de la cara,
// punch-ins hacia la cara. Agrega: cortes secos o transiciones por toma, zoom que sigue un
// punto (el mate), rótulos arriba sobre el ligustro, gancho con texto desde el primer cuadro
// y efectos de sonido sincronizados.
import {
  AbsoluteFill,
  Audio,
  CalculateMetadataFunction,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from "remotion";
import { z } from "zod";
import { brand } from "../brand";
import { fuenteInter, fuentePlayfair } from "../fonts";

const palabraSchema = z.object({ w: z.string(), a: z.number(), b: z.number(), clave: z.boolean().optional() });
const frase = z.array(palabraSchema);

const tomaSchema = z.object({
  archivo: z.string(),
  inicio: z.number(),
  fin: z.number(),
  cx: z.number(),
  cy: z.number(),
  base: z.number().optional(),
  zoom: z.number().optional(),
  punch: z.array(z.object({ t: z.number(), z: z.number() })).optional(),
  // Zoom que sigue un punto: puntos clave (t en s del archivo) con origen (x, y) y escala extra z.
  foco: z.array(z.object({ t: z.number(), x: z.number(), y: z.number(), z: z.number() })).optional(),
  frases: z.array(frase),
  subY: z.number().optional(),
  salida: z.enum(["corte", "whipIzq", "whipDer", "zoom", "fundido"]).optional(),
  rotulos: z
    .array(z.object({ texto: z.string(), desde: z.number(), hasta: z.number(), estilo: z.enum(["gancho", "dato"]), sobre: z.string().optional() }))
    .optional(),
  // Efectos: t en segundos del archivo (puede pasarse de "fin" para caer en la transición).
  sfx: z.array(z.object({ a: z.string(), t: z.number(), v: z.number() })).optional(),
});

export const diaMateSchema = z.object({
  tomas: z.array(tomaSchema),
  cierreTitulo: z.string(),
  cierreBajada: z.string(),
  cierreSfx: z.string().optional(),
  duracionCierre: z.number(),
});

type Props = z.infer<typeof diaMateSchema>;
type Toma = z.infer<typeof tomaSchema>;

const FPS = 30;
const TR = 9;
const f = (s: number) => Math.round(s * FPS);
const durToma = (t: Toma) => f(t.fin - t.inicio);
const solape = (t: Toma, ultima: boolean) => (ultima || !t.salida || t.salida === "corte" ? 0 : TR);

const linea = (p: Props) => {
  let desde = 0;
  const items = p.tomas.map((t, k) => {
    const o = { desde, dur: durToma(t) };
    desde += o.dur - solape(t, k === p.tomas.length - 1);
    return o;
  });
  return { items, cierreDesde: desde - TR };
};

export const calculateDiaMateMetadata: CalculateMetadataFunction<Props> = ({ props }) => {
  const { cierreDesde } = linea(props);
  return { durationInFrames: cierreDesde + f(props.duracionCierre) };
};

const easeIn = Easing.bezier(0.55, 0, 0.9, 0.4);
const easeOut = Easing.bezier(0.1, 0.6, 0.45, 1);
const easeWhip = Easing.bezier(0.65, 0, 0.35, 1);
const easeSuave = Easing.bezier(0.45, 0, 0.25, 1);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Trans = Toma["salida"];
const estiloTransicion = (frame: number, dur: number, entrada: Trans | undefined, salida: Trans | undefined) => {
  let tx = 0;
  let s = 1;
  let blur = 0;
  let op = 1;
  if (entrada && entrada !== "corte" && frame < TR) {
    const k = interpolate(frame, [0, TR], [1, 0], { ...cl, easing: easeOut });
    const w = 1 - interpolate(frame, [0, TR], [0, 1], { ...cl, easing: easeWhip });
    if (entrada === "whipIzq") tx += 100 * w;
    if (entrada === "whipDer") tx -= 100 * w;
    if (entrada === "whipIzq" || entrada === "whipDer") blur = Math.max(blur, 64 * Math.sin((Math.PI * w) / 2));
    if (entrada === "zoom") {
      s *= 1 + 0.6 * k;
      op = interpolate(frame, [0, TR * 0.5], [0, 1], cl);
    }
    if (entrada === "fundido") op = 1 - k;
    blur = Math.max(blur, (entrada === "fundido" ? 0 : 36) * k);
  }
  if (salida && salida !== "corte" && frame > dur - TR) {
    const k = interpolate(frame, [dur - TR, dur], [0, 1], { ...cl, easing: easeIn });
    const w = interpolate(frame, [dur - TR, dur], [0, 1], { ...cl, easing: easeWhip });
    if (salida === "whipIzq") tx -= 100 * w;
    if (salida === "whipDer") tx += 100 * w;
    if (salida === "whipIzq" || salida === "whipDer") blur = Math.max(blur, 64 * Math.sin((Math.PI * w) / 2));
    if (salida === "zoom") s *= 1 + 1.4 * k;
    blur = Math.max(blur, (salida === "fundido" ? 0 : 36) * k);
  }
  return { tx, s, blur, op };
};

const Subtitulo: React.FC<{ palabras: z.infer<typeof frase>; desde: number; y: number }> = ({ palabras, desde, y }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = desde + frame / fps;
  const pop = spring({ frame, fps, config: { damping: 16, stiffness: 240 }, durationInFrames: 7 });
  return (
    <div style={{ position: "absolute", top: y, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          maxWidth: 840,
          padding: "12px 26px 14px",
          borderRadius: 14,
          backgroundColor: "rgba(45,48,80,0.88)",
          boxShadow: "0 6px 18px rgba(28,26,23,0.28)",
          textAlign: "center",
          lineHeight: 1.15,
          opacity: pop,
          transform: `translateY(${(1 - pop) * 14}px)`,
        }}
      >
        {palabras.map((p, i) => {
          const dicha = t >= p.a - 0.04;
          const k = interpolate(t, [p.a - 0.04, p.a + 0.1], [0, 1], cl);
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                marginRight: i < palabras.length - 1 ? "0.28em" : 0,
                fontFamily: p.clave ? fuentePlayfair : fuenteInter,
                fontStyle: p.clave ? "italic" : "normal",
                fontWeight: p.clave ? 700 : 600,
                fontSize: p.clave ? 50 : 44,
                color: p.clave ? brand.colors.cueroClaro : brand.colors.claro,
                opacity: dicha ? 0.35 + 0.65 * k : 0.35,
                transform: `translateY(${(1 - k) * 4}px)`,
              }}
            >
              {p.w}
            </span>
          );
        })}
      </div>
    </div>
  );
};

// Gancho: visible desde el primer cuadro (para quien mira sin sonido), con un asentamiento suave.
const RotuloGancho: React.FC<{ texto: string; sobre?: string }> = ({ texto, sobre }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 18, stiffness: 120 } });
  const out = interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], cl);
  return (
    <div style={{ position: "absolute", top: 250, width: "100%", textAlign: "center", opacity: out }}>
      {sobre ? (
        <div
          style={{
            display: "inline-block",
            fontFamily: fuenteInter,
            fontWeight: 700,
            fontSize: 28,
            letterSpacing: 9,
            color: brand.colors.claro,
            backgroundColor: brand.colors.azul,
            padding: "9px 22px 9px 31px",
            borderRadius: 6,
            marginBottom: 18,
          }}
        >
          {sobre}
        </div>
      ) : null}
      <div>
        <span
          style={{
            display: "inline-block",
            fontFamily: fuentePlayfair,
            fontWeight: 700,
            fontSize: 92,
            lineHeight: 1.0,
            color: brand.colors.azul,
            backgroundColor: brand.colors.claro,
            padding: "14px 34px 22px",
            borderRadius: 10,
            boxShadow: "0 10px 30px rgba(28,26,23,0.30)",
            transform: `scale(${1.08 - 0.08 * s})`,
          }}
        >
          {texto}
        </span>
      </div>
    </div>
  );
};

const RotuloDato: React.FC<{ texto: string }> = ({ texto }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const a = spring({ frame, fps, config: { damping: 16 } });
  const out = interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], cl);
  return (
    <div style={{ position: "absolute", top: 270, width: "100%", textAlign: "center", opacity: a * out }}>
      <span
        style={{
          display: "inline-block",
          fontFamily: fuenteInter,
          fontWeight: 700,
          fontSize: 34,
          letterSpacing: 5,
          textTransform: "uppercase",
          color: brand.colors.azul,
          backgroundColor: brand.colors.crema,
          padding: "12px 28px",
          borderRadius: 999,
          boxShadow: "0 6px 18px rgba(28,26,23,0.25)",
          transform: `translateY(${(1 - a) * -16}px)`,
        }}
      >
        {texto}
      </span>
    </div>
  );
};

// Escala y origen del encuadre según los puntos de foco.
const encuadre = (t: Toma, tSeg: number) => {
  const fo = t.foco ?? [];
  if (!fo.length || tSeg <= fo[0].t) {
    return { z: 1, ox: t.cx, oy: t.cy, enFoco: 0 };
  }
  // Puntos clave explícitos: el primero suele ser el encuadre normal (cx, cy, 1).
  const tramos = fo;
  let i = 0;
  while (i < tramos.length - 1 && tSeg > tramos[i + 1].t) i++;
  if (i === tramos.length - 1) {
    const u = tramos[i];
    return { z: u.z, ox: u.x, oy: u.y, enFoco: u.z > 1.2 ? 1 : 0 };
  }
  const a = tramos[i];
  const b = tramos[i + 1];
  const k = interpolate(tSeg, [a.t, b.t], [0, 1], { ...cl, easing: easeSuave });
  const z = a.z + (b.z - a.z) * k;
  return { z, ox: a.x + (b.x - a.x) * k, oy: a.y + (b.y - a.y) * k, enFoco: z > 1.2 ? 1 : 0 };
};

const TomaVideo: React.FC<{ t: Toma; dur: number; entrada?: Trans; ultima: boolean }> = ({ t, dur, entrada, ultima }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tSeg = t.inicio + frame / fps;
  const finVideo = f(t.fin - t.inicio);

  const lento = interpolate(frame, [0, finVideo], [t.base ?? 1, t.zoom ?? (t.base ?? 1) * 1.05], { ...cl, easing: Easing.bezier(0.3, 0, 0.4, 1) });
  const punch = (t.punch ?? []).reduce(
    (acc, p) => acc * (1 + (p.z - 1) * spring({ frame: frame - f(p.t - t.inicio), fps, config: { damping: 20, stiffness: 90 } })),
    1,
  );
  const en = encuadre(t, tSeg);
  const escala = lento * punch * en.z;

  const tr = estiloTransicion(frame, dur, entrada, ultima ? undefined : t.salida);
  const vol = interpolate(frame, [0, 2, finVideo - 2, finVideo], [0, 1, 1, 0], cl);

  const fr = t.frases.findIndex((ph, i) => {
    const sig = t.frases[i + 1];
    const fin = sig ? sig[0].a - 0.02 : ph[ph.length - 1].b + 0.35;
    return tSeg >= ph[0].a - 0.05 && tSeg < fin;
  });
  const conTransicion = t.salida && t.salida !== "corte" && !ultima;

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `translateX(${tr.tx}%) scale(${tr.s})`,
          filter: tr.blur > 0.5 ? `blur(${tr.blur}px)` : undefined,
          opacity: tr.op,
        }}
      >
        <AbsoluteFill style={{ transform: `scale(${escala})`, transformOrigin: `${en.ox * 100}% ${en.oy * 100}%` }}>
          <OffthreadVideo src={staticFile(t.archivo)} trimBefore={f(t.inicio)} volume={vol} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </AbsoluteFill>
      </AbsoluteFill>
      {(t.rotulos ?? []).map((r, i) => (
        <Sequence key={`r${i}`} from={Math.max(0, f(r.desde - t.inicio))} durationInFrames={f(r.hasta - Math.max(r.desde, t.inicio))} layout="none">
          {r.estilo === "gancho" ? <RotuloGancho texto={r.texto} sobre={r.sobre} /> : <RotuloDato texto={r.texto} />}
        </Sequence>
      ))}
      {fr >= 0 && !(conTransicion && frame > dur - TR + 2) ? (
        <Sequence from={Math.max(0, f(t.frases[fr][0].a - 0.05 - t.inicio))} layout="none" key={fr}>
          <Subtitulo palabras={t.frases[fr]} desde={Math.max(t.inicio, t.frases[fr][0].a - 0.05)} y={t.subY ?? 1330} />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};

const Cierre: React.FC<{ titulo: string; bajada: string }> = ({ titulo, bajada }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const entra = interpolate(frame, [0, TR], [0, 1], cl);
  const a = spring({ frame: frame - 4, fps, config: { damping: 15 } });
  const b = spring({ frame: frame - 10, fps, config: { damping: 15 } });
  return (
    <AbsoluteFill style={{ backgroundColor: brand.colors.azul, opacity: entra, justifyContent: "center", alignItems: "center", textAlign: "center", gap: 30 }}>
      <Img src={staticFile(brand.logo.sobreAzul)} style={{ width: 460, transform: `scale(${1.25 - 0.25 * a})`, opacity: a }} />
      <div style={{ fontFamily: fuentePlayfair, fontWeight: 700, fontSize: 92, lineHeight: 1.02, color: brand.colors.claro, padding: "0 80px", transform: `translateY(${(1 - b) * 30}px)`, opacity: b }}>
        {titulo}
      </div>
      <div style={{ width: 140 * b, height: 3, backgroundColor: brand.colors.cueroClaro, opacity: 0.8 }} />
      <div style={{ fontFamily: fuenteInter, fontWeight: 600, fontSize: 34, letterSpacing: 6, textTransform: "uppercase", color: brand.colors.cueroClaro, opacity: b }}>{bajada}</div>
    </AbsoluteFill>
  );
};

export const DiaMate: React.FC<Props> = (p) => {
  const { items, cierreDesde } = linea(p);
  return (
    <AbsoluteFill style={{ backgroundColor: brand.colors.carbon }}>
      {items.map((it, k) => (
        <Sequence key={k} from={it.desde} durationInFrames={it.dur}>
          <TomaVideo t={p.tomas[k]} dur={it.dur} entrada={k > 0 ? p.tomas[k - 1].salida : undefined} ultima={k === items.length - 1} />
        </Sequence>
      ))}
      {items.flatMap((it, k) =>
        (p.tomas[k].sfx ?? []).map((s, i) => (
          <Sequence key={`s${k}-${i}`} from={Math.max(0, it.desde + f(s.t - p.tomas[k].inicio))} layout="none">
            <Audio src={staticFile(s.a)} volume={s.v} />
          </Sequence>
        )),
      )}
      <Sequence from={cierreDesde}>
        <Cierre titulo={p.cierreTitulo} bajada={p.cierreBajada} />
        {p.cierreSfx ? <Audio src={staticFile(p.cierreSfx)} volume={0.5} /> : null}
      </Sequence>
    </AbsoluteFill>
  );
};
