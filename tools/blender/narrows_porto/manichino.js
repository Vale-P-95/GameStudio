// Manichino di 1,75 m in pose fisse, guida per le tavole di movimento di Wren.
// Ogni segmento ha una direzione nel mondo: un angolo in gradi (0 in basso, + in avanti) o un vettore [avanti, su, destra].
import * as T from 'three'

const L = { coscia: 0.43, tibia: 0.42, piede: 0.2, busto: 0.48, collo: 0.21, braccio: 0.3, avambraccio: 0.27, lama: 0.73 }
const ANCA = 0.1, SPALLA = 0.19

export const POSE = {
  // camminata: appoggio del tallone, carico, passaggio, spinta
  passo1: { b: 3, cR: 25, tR: 19, pR: 108, cL: -18, tL: -32, pL: 62, aR: -24, fR: -6, aL: 20, fL: 40 },
  passo2: { b: 5, cR: 21, tR: 3, pR: 90, cL: -9, tL: -48, pL: 42, aR: -16, fR: 4, aL: 13, fL: 34 },
  passo3: { b: 2, cR: 3, tR: -1, pR: 90, cL: 19, tL: -40, pL: 62, aR: -2, fR: 14, aL: -2, fL: 16 },
  passo4: { b: 3, cR: -15, tR: -24, pR: 66, cL: 28, tL: 4, pL: 88, aR: 18, fR: 38, aL: -20, fL: -2 },
  // corsa: contatto, carico, spinta, volo
  corsa1: { b: 10, cR: 32, tR: 9, pR: 94, cL: -4, tL: -92, pL: 20, aR: -46, fR: 34, aL: 24, fL: 108 },
  corsa2: { b: 13, cR: 30, tR: -20, pR: 90, cL: 16, tL: -92, pL: 5, aR: -22, fR: 58, aL: 2, fL: 84 },
  corsa3: { b: 12, cR: -24, tR: -36, pR: 52, cL: 62, tL: -18, pL: 76, aR: 28, fR: 112, aL: -48, fL: 36 },
  corsa4: { b: 10, cR: -18, tR: -84, pR: 10, cL: 46, tL: 12, pL: 88, aR: 24, fR: 106, aL: -44, fL: 38, su: 0.14 },
  // spada
  fermo: { b: 0, cR: [0.02, -1, 0.1], tR: [-0.02, -1, 0.05], pR: [0.9, 0, 0.35], cL: [0.12, -1, -0.12], tL: [-0.02, -1, -0.06], pL: [0.95, 0, -0.2], aR: [-0.05, -1, 0.22], fR: [0.3, -1, 0.08], aL: [0, -1, -0.2], fL: [0.22, -1, 0.02], lama: [0.5, -0.85, 0.12] },
  guardia: { b: 9, giro: 18, cR: [-0.18, -1, 0.3], tR: [-0.42, -1, 0.1], pR: [0.75, 0, 0.6], cL: [0.62, -1, -0.12], tL: [-0.05, -1, -0.02], pL: [1, 0, -0.05], aR: [0.15, -1, 0.2], fR: [0.75, 0.1, -0.5], aL: [0.42, -1, -0.05], fL: [0.62, 0.05, 0.62], lama: [0.55, 0.85, -0.1], due: true },
  estrae: { b: 5, giro: -22, cR: [-0.1, -1, 0.2], tR: [-0.2, -1, 0.06], pR: [0.85, 0, 0.5], cL: [0.35, -1, -0.12], tL: [0.0, -1, -0.04], pL: [1, 0, -0.1], aR: [0.55, -0.65, -0.25], fR: [0.12, -0.3, -0.95], aL: [-0.3, -1, -0.3], fL: [0.35, -0.75, 0.1], lama: [-0.62, -0.75, -0.22] },
  leggero1: { b: 2, giro: 38, cR: [-0.28, -1, 0.2], tR: [-0.4, -1, 0.06], pR: [0.7, 0, 0.7], cL: [0.42, -1, -0.12], tL: [0.02, -1, -0.02], pL: [1, 0, 0], aR: [-0.35, 0.05, 1], fR: [0.05, 1, -0.1], aL: [0.6, -0.8, -0.1], fL: [0.8, 0.1, 0.35], lama: [-0.75, 0.6, 0.25] },
  leggero2: { b: 14, giro: -12, cR: [0.72, -1, 0.08], tR: [-0.02, -1, 0.02], pR: [1, 0, 0.1], cL: [-0.35, -1, -0.2], tL: [-0.7, -1, -0.06], pL: [0.72, -0.5, -0.3], aR: [0.95, -0.12, 0.12], fR: [1, -0.12, -0.12], aL: [-0.4, -0.9, -0.4], fL: [0.2, -0.6, -0.5], lama: [0.92, 0.02, -0.38] },
  leggero3: { b: 10, giro: -40, cR: [0.55, -1, 0.05], tR: [-0.06, -1, 0.02], pR: [1, 0, 0.1], cL: [-0.22, -1, -0.2], tL: [-0.55, -1, -0.06], pL: [0.75, -0.4, -0.3], aR: [0.55, -0.6, -0.55], fR: [0.25, -0.35, -0.9], aL: [-0.4, -1, -0.35], fL: [0.3, -0.7, -0.3], lama: [-0.2, -0.45, -0.95] },
  forte1: { b: -7, giro: 10, cR: [-0.2, -1, 0.22], tR: [-0.45, -1, 0.06], pR: [0.75, 0, 0.6], cL: [0.5, -1, -0.12], tL: [0.05, -1, -0.02], pL: [1, 0, 0], aR: [0.25, 1, 0.12], fR: [-0.55, 0.75, -0.55], aL: [0.4, 1, 0.1], fL: [-0.45, 0.75, 0.5], lama: [-0.9, -0.3, 0.1], due: true },
  forte2: { b: 30, giro: -4, cR: [0.95, -0.75, 0.1], tR: [-0.12, -1, 0.02], pR: [1, 0, 0.1], cL: [-0.55, -1, -0.15], tL: [-0.95, -0.75, -0.04], pL: [0.6, -0.75, -0.2], aR: [0.85, -0.5, -0.12], fR: [0.95, -0.25, -0.3], aL: [0.9, -0.5, 0.25], fL: [0.85, -0.25, 0.35], lama: [0.95, -0.22, 0], due: true },
  forte3: { b: 22, giro: -6, cR: [0.75, -0.9, 0.12], tR: [-0.18, -1, 0.02], pR: [1, 0, 0.15], cL: [-0.2, -1, -0.18], tL: [-0.75, -0.85, -0.05], pL: [0.7, -0.6, -0.2], aR: [0.3, -1, -0.05], fR: [0.7, -0.6, -0.3], aL: [0.4, -1, 0.2], fL: [0.6, -0.6, 0.45], lama: [0.75, -0.6, 0.05], due: true },
  // salto: carica, stacco, punto più alto, atterraggio
  salto1: { b: 38, cR: 68, tR: -32, pR: 90, cL: 60, tL: -36, pL: 90, aR: -58, fR: -34, aL: -50, fL: -26 },
  salto2: { b: 7, cR: -10, tR: -16, pR: 26, cL: 48, tL: -28, pL: 60, aR: 118, fR: 142, aL: 92, fL: 128, su: 0.06 },
  salto3: { b: 12, cR: 28, tR: -52, pR: 40, cL: 72, tL: -4, pL: 82, aR: 62, fR: 92, aL: -42, fL: 8, su: 0.6 },
  salto4: { b: 34, cR: 74, tR: -28, pR: 90, cL: 52, tL: -40, pL: 84, aR: 38, fR: 72, aL: 20, fL: 60 },
  // capriola: tuffo basso, spalla a terra, schiena a terra, ripresa
  capriola1: { b: 104, cR: 34, tR: -22, pR: 70, cL: -14, tL: -34, pL: 50, aR: 34, fR: 6, aL: 44, fL: 12 },
  capriola2: { b: 152, cR: -62, tR: -150, pR: 170, cL: -40, tL: -128, pL: 180, aR: 74, fR: 128, aL: 60, fL: 120 },
  capriola3: { b: 272, cR: 152, tR: 48, pR: 128, cL: 164, tL: 62, pL: 140, aR: 76, fR: 118, aL: 72, fL: 112 },
  capriola4: { b: 36, cR: 88, tR: -14, pR: 90, cL: 26, tL: -72, pL: 62, aR: 34, fR: 70, aL: -28, fL: 16 },
}

const dir = a => (Array.isArray(a) ? new T.Vector3(...a) : new T.Vector3(Math.sin(a * Math.PI / 180), -Math.cos(a * Math.PI / 180), 0)).normalize()

/** Costruisce il manichino in una posa, rivolto verso +x, con il punto più basso a terra. */
export function figura(nome) {
  const p = POSE[nome], g = new T.Group(), punti = []
  const osso = (a, d, lungo, raggio, c) => {
    const b = a.clone().addScaledVector(d, lungo)
    const m = new T.Mesh(new T.CapsuleGeometry(raggio, lungo, 6, 14), new T.MeshLambertMaterial({ color: c }))
    m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d)
    m.castShadow = true; m.receiveShadow = true; g.add(m); punti.push([a, raggio], [b, raggio]); return b
  }
  const giro = (p.giro || 0) * Math.PI / 180, lato = new T.Vector3(-Math.sin(giro), 0, Math.cos(giro))
  const su = dir(180 - p.b), bacino = new T.Vector3()
  const petto = osso(bacino, su, L.busto, 0.125, '#c8821c')
  const testa = petto.clone().addScaledVector(su.clone().lerp(new T.Vector3(0, 1, 0), p.b < 90 ? 0.55 : 0).normalize(), L.collo + 0.05)
  const t = new T.Mesh(new T.SphereGeometry(0.115, 18, 14), new T.MeshLambertMaterial({ color: '#4b382b' })); t.scale.set(1, 1.15, 0.9)
  t.position.copy(testa); t.castShadow = true; g.add(t); punti.push([testa, 0.12])
  const naso = new T.Mesh(new T.ConeGeometry(0.03, 0.07, 8), new T.MeshLambertMaterial({ color: '#e0b08f' }))
  const avanti = new T.Vector3(Math.cos(p.b < 90 ? 0 : -p.b * Math.PI / 180), Math.sin(p.b < 90 ? 0 : -p.b * Math.PI / 180), 0)
  naso.position.copy(testa).addScaledVector(avanti, 0.13); naso.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), avanti); g.add(naso)
  const mani = {}
  for (const [s, k] of [['R', 1], ['L', -1]]) {
    const scuro = s === 'L' ? '#3d322b' : '#5b4a3f'
    const anca = new T.Vector3(0, -0.02, ANCA * k), gin = osso(anca, dir(p['c' + s]), L.coscia, 0.072, scuro)
    const cav = osso(gin, dir(p['t' + s]), L.tibia, 0.056, s === 'L' ? '#54361e' : '#75502f'); osso(cav, dir(p['p' + s]), L.piede, 0.045, s === 'L' ? '#54361e' : '#75502f')
    const spalla = petto.clone().addScaledVector(su, -0.03).addScaledVector(lato, SPALLA * k)
    const gom = osso(spalla, dir(p['a' + s]), L.braccio, 0.05, s === 'L' ? '#8f5c12' : '#c8821c')
    mani[s] = osso(gom, dir(p['f' + s]), L.avambraccio, 0.04, '#e0b08f')
  }
  if (p.lama) {
    const d = dir(p.lama), h = mani.R
    osso(h.clone().addScaledVector(d, -0.13), d, 0.2, 0.017, '#2f2620')
    osso(h.clone().addScaledVector(d, 0.07), d, L.lama, 0.02, '#c9d3da')
    const gu = new T.Mesh(new T.BoxGeometry(0.17, 0.03, 0.03), new T.MeshLambertMaterial({ color: '#b98a3c' }))
    gu.position.copy(h).addScaledVector(d, 0.07); gu.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d); g.add(gu)
  }
  const basso = Math.min(...punti.map(([v, r]) => v.y - r)), fuori = new T.Group()
  g.position.y = -basso + (p.su || 0); fuori.add(g); return fuori
}
