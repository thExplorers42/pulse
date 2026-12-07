import { Interactable } from "InteractionKit.lspkg/Components/Interaction/Interactable/Interactable";
import { Button } from "UIKit.lspkg/Scripts/Components/Button/Button";
import { System3 } from "UIKit.lspkg/Scripts/Themes/System-3.0/System3";
import { ThemeService } from "UIKit.lspkg/Scripts/Themes/ThemeService";

// First Response: a CPR rhythm and triage DRILL on a labeled training manikin.
// TRAINING SIMULATION · NOT MEDICAL ADVICE · CALL YOUR LOCAL EMERGENCY NUMBER.
// - Compressions are counted from pinches on the chest target; the rate comes from the time between
//   pinches. Nothing measures depth, recoil or hand position, and nothing here claims to.
// - The "remote instructor" is a scripted stand-in: pre-written lines, pre-generated synthetic voice,
//   pre-drawn annotations. There is no live link and no AI at runtime.
// - Casualty states in the triage drill are simulated values on cards. Nothing is sensed.
// Colour language: cyan = ghost hands, gold = rhythm locked in band, pink = instructor ink.

type Phase = "boot" | "arrive" | "title" | "greet" | "demo" | "practice" | "practiceDone" | "triage" | "summary";

const TARGET_MIN = 100;
const TARGET_MAX = 120;
const METRO_BPM = 110;
const BEAT = 60 / METRO_BPM;
const ROUND_COUNT = 30;
const LOCK_STREAK = 5;
const GHOST_MAX = 0.8;
const PRESS_CM = 1.8; // visual chest/hand travel per compression (matches the manikin's Compress morph)
// Ghost-hand pose on the chest (tuned in Preview): fingers point across the chest, away from the learner.
const HAND_YAW = Math.PI;
const HAND_YAW_R = Math.PI / 2;
const HAND_YAW_L = -Math.PI / 2;
const HAND_POS_R = new vec3(0, 0, 4.5);
const HAND_POS_L = new vec3(0, 0, 4.0);

// Bright palette for the additive display (dark renders transparent).
const CYAN = new vec4(0.3, 0.88, 1, 1);
const GOLD = new vec4(1, 0.84, 0.3, 1);
const PINK = new vec4(1, 0.48, 0.86, 1);
const CORAL = new vec4(1, 0.52, 0.45, 1);
const GREEN = new vec4(0.5, 1, 0.62, 1);
const AMBER = new vec4(1, 0.74, 0.28, 1);
const SKY = new vec4(0.62, 0.8, 1, 1);
const WHITE = new vec4(1, 1, 1, 1);
const SOFT = new vec4(0.84, 0.9, 1, 1);
const PANEL = new vec4(0.16, 0.24, 0.42, 0.72);

interface Case {
  title: string;
  scene: string;
  responsive: boolean;
  breathing: boolean;
  choices: string[];
  right: number;
  why: string;
  wrong: string;
}

// Generic lay-rescuer training wording only (see README for the published guidance this follows).
const CASES: Case[] = [
  {
    title: "Casualty 1 of 3", scene: "Adult collapsed on the floor.", responsive: false, breathing: false,
    choices: ["Wait and watch", "Call · start CPR", "Recovery position"], right: 1,
    why: "Right call: no response, not\nbreathing normally → call, CPR.",
    wrong: "Not breathing normally:\ncall, then start CPR.",
  },
  {
    title: "Casualty 2 of 3", scene: "Adult found slumped in a chair.", responsive: false, breathing: true,
    choices: ["Start CPR", "Leave them to rest", "Call · recovery position"], right: 2,
    why: "Right call: breathing but no\nresponse → call, recovery position.",
    wrong: "They are breathing:\ncall, use the recovery position.",
  },
  {
    title: "Casualty 3 of 3", scene: "Adult sat down, feeling faint.", responsive: true, breathing: true,
    choices: ["Stay · reassure · ask", "Start CPR", "Recovery position"], right: 0,
    why: "Right call: they respond and\nbreathe. Stay, call if needed.",
    wrong: "They respond and breathe:\nno CPR. Stay with them.",
  },
];

function clamp01(v: number): number { return Math.max(0, Math.min(1, v)); }
function smooth(t: number): number { t = clamp01(t); return t * t * (3 - 2 * t); }
function easeOutBack(t: number): number {
  t = clamp01(t);
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
}
function lerp(a: number, b: number, t: number): number { return a + (b - a) * t; }
function mix(a: vec4, b: vec4, t: number): vec4 {
  return new vec4(lerp(a.x, b.x, t), lerp(a.y, b.y, t), lerp(a.z, b.z, t), lerp(a.w, b.w, t));
}

function child(parent: SceneObject, name: string, x = 0, y = 0, z = 0): SceneObject {
  const object = global.scene.createSceneObject(name);
  object.setParent(parent);
  object.getTransform().setLocalPosition(new vec3(x, y, z));
  return object;
}

// ---------------------------------------------------------------- procedural geometry (fresh code)

class Geo {
  private v: number[] = [];
  private i: number[] = [];
  private n = 0;

  vert(p: vec3, nrm: vec3, u = 0, w = 0): number {
    this.v.push(p.x, p.y, p.z, nrm.x, nrm.y, nrm.z, u, w);
    return this.n++;
  }
  tri(a: number, b: number, c: number): void { this.i.push(a, b, c); }

  // Flat ring in the XZ plane (facing +Y), optionally only an arc [a0, a1].
  annulus(rIn: number, rOut: number, seg = 48, a0 = 0, a1 = Math.PI * 2, y = 0): void {
    const up = new vec3(0, 1, 0);
    const base = this.n;
    for (let s = 0; s <= seg; s++) {
      const a = a0 + (a1 - a0) * s / seg, c = Math.cos(a), sn = Math.sin(a);
      this.vert(new vec3(c * rIn, y, sn * rIn), up);
      this.vert(new vec3(c * rOut, y, sn * rOut), up);
    }
    for (let s = 0; s < seg; s++) {
      const k = base + s * 2;
      this.tri(k, k + 2, k + 1); this.tri(k + 1, k + 2, k + 3);
    }
  }

  // Rounded rectangle in the XY plane facing +Z.
  roundRect(w: number, h: number, r: number, z = 0, seg = 6): void {
    const f = new vec3(0, 0, 1);
    const c = this.vert(new vec3(0, 0, z), f);
    const pts: vec3[] = [];
    const corners = [[w / 2 - r, h / 2 - r, 0], [-w / 2 + r, h / 2 - r, 90], [-w / 2 + r, -h / 2 + r, 180], [w / 2 - r, -h / 2 + r, 270]];
    for (const [cx, cy, deg] of corners) {
      for (let s = 0; s <= seg; s++) {
        const a = (deg + 90 * s / seg) * Math.PI / 180;
        pts.push(new vec3(cx + Math.cos(a) * r, cy + Math.sin(a) * r, z));
      }
    }
    const first = this.n;
    for (const p of pts) this.vert(p, f);
    for (let k = 0; k < pts.length; k++) this.tri(c, first + k, first + (k + 1) % pts.length);
  }

  // Disc in the XY plane facing +Z.
  disc(r: number, seg = 40, z = 0): void {
    const f = new vec3(0, 0, 1);
    const c = this.vert(new vec3(0, 0, z), f);
    const first = this.n;
    for (let s = 0; s < seg; s++) {
      const a = Math.PI * 2 * s / seg;
      this.vert(new vec3(Math.cos(a) * r, Math.sin(a) * r, z), f);
    }
    for (let s = 0; s < seg; s++) this.tri(c, first + s, first + (s + 1) % seg);
  }

  // Ring in the XY plane facing +Z.
  ringXY(rIn: number, rOut: number, seg = 48, z = 0): void {
    const f = new vec3(0, 0, 1);
    const base = this.n;
    for (let s = 0; s <= seg; s++) {
      const a = Math.PI * 2 * s / seg, c = Math.cos(a), sn = Math.sin(a);
      this.vert(new vec3(c * rIn, sn * rIn, z), f);
      this.vert(new vec3(c * rOut, sn * rOut, z), f);
    }
    for (let s = 0; s < seg; s++) {
      const k = base + s * 2;
      this.tri(k, k + 1, k + 2); this.tri(k + 1, k + 3, k + 2);
    }
  }

  // Round tube along a polyline (marker ink). `upTo` in [0,1] draws only that fraction of the length.
  tube(path: vec3[], radius: number, upTo = 1, sides = 7): void {
    if (path.length < 2) return;
    const lens = [0];
    for (let k = 1; k < path.length; k++) lens.push(lens[k - 1] + path[k].sub(path[k - 1]).length);
    const total = lens[lens.length - 1] * clamp01(upTo);
    if (total <= 0.01) return;
    const pts: vec3[] = [path[0]];
    for (let k = 1; k < path.length; k++) {
      if (lens[k] <= total) { pts.push(path[k]); continue; }
      const t = (total - lens[k - 1]) / (lens[k] - lens[k - 1]);
      pts.push(vec3.lerp(path[k - 1], path[k], t));
      break;
    }
    if (pts.length < 2) return;
    let prevRing = -1;
    for (let k = 0; k < pts.length; k++) {
      const dir = (k < pts.length - 1 ? pts[k + 1].sub(pts[k]) : pts[k].sub(pts[k - 1])).normalize();
      let side = dir.cross(new vec3(0, 1, 0));
      if (side.length < 0.1) side = dir.cross(new vec3(1, 0, 0));
      side = side.normalize();
      const up = side.cross(dir).normalize();
      const ring = this.n;
      for (let s = 0; s < sides; s++) {
        const a = Math.PI * 2 * s / sides;
        const nrm = side.uniformScale(Math.cos(a)).add(up.uniformScale(Math.sin(a)));
        this.vert(pts[k].add(nrm.uniformScale(radius)), nrm);
      }
      if (prevRing >= 0) {
        for (let s = 0; s < sides; s++) {
          const a = prevRing + s, b = prevRing + (s + 1) % sides, c = ring + s, d = ring + (s + 1) % sides;
          this.tri(a, c, b); this.tri(b, c, d);
        }
      }
      prevRing = ring;
    }
    // Round-ish end caps.
    this.cap(pts[0], pts[0].sub(pts[1]).normalize(), radius);
    this.cap(pts[pts.length - 1], pts[pts.length - 1].sub(pts[pts.length - 2]).normalize(), radius);
  }

  private cap(at: vec3, out: vec3, r: number): void {
    const tip = this.vert(at.add(out.uniformScale(r * 0.8)), out);
    let side = out.cross(new vec3(0, 1, 0));
    if (side.length < 0.1) side = out.cross(new vec3(1, 0, 0));
    side = side.normalize();
    const up = side.cross(out).normalize();
    const first = this.n;
    for (let s = 0; s < 7; s++) {
      const a = Math.PI * 2 * s / 7;
      const nrm = side.uniformScale(Math.cos(a)).add(up.uniformScale(Math.sin(a)));
      this.vert(at.add(nrm.uniformScale(r)), nrm);
    }
    for (let s = 0; s < 7; s++) this.tri(tip, first + (s + 1) % 7, first + s);
  }

  // Cone (arrow head) from base centre along dir.
  cone(base: vec3, dir: vec3, length: number, r: number, sides = 12): void {
    const d = dir.normalize();
    let side = d.cross(new vec3(0, 1, 0));
    if (side.length < 0.1) side = d.cross(new vec3(1, 0, 0));
    side = side.normalize();
    const up = side.cross(d).normalize();
    const tip = this.vert(base.add(d.uniformScale(length)), d);
    const first = this.n;
    for (let s = 0; s < sides; s++) {
      const a = Math.PI * 2 * s / sides;
      const nrm = side.uniformScale(Math.cos(a)).add(up.uniformScale(Math.sin(a)));
      this.vert(base.add(nrm.uniformScale(r)), nrm);
    }
    const back = this.vert(base, d.uniformScale(-1));
    for (let s = 0; s < sides; s++) {
      this.tri(tip, first + (s + 1) % sides, first + s);
      this.tri(back, first + s, first + (s + 1) % sides);
    }
  }

  mesh(): RenderMesh {
    const mb = new MeshBuilder([
      { name: "position", components: 3 },
      { name: "normal", components: 3, normalized: true },
      { name: "texture0", components: 2 },
    ]);
    mb.topology = MeshTopology.Triangles;
    mb.indexType = MeshIndexType.UInt16;
    if (this.n === 0) {
      // Degenerate placeholder so an empty mesh never errors.
      mb.appendVerticesInterleaved([0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0]);
      mb.appendIndices([0, 1, 2]);
    } else {
      mb.appendVerticesInterleaved(this.v);
      mb.appendIndices(this.i);
    }
    mb.updateMesh();
    return mb.getMesh();
  }
}

// ---------------------------------------------------------------- the Lens

@component
export class FirstResponse extends BaseScriptComponent {
  @input stage!: SceneObject;
  @input aed!: SceneObject;
  @input guideMaterial!: Material;
  @input @allowUndefined font: Font;
  @input @allowUndefined instructorIcon: Texture;
  @input @allowUndefined iconMaterial: Material;
  @input @allowUndefined rightHandRig: ObjectPrefab;
  @input @allowUndefined rightHandMesh: ObjectPrefab;
  @input @allowUndefined leftHandRig: ObjectPrefab;
  @input @allowUndefined leftHandMesh: ObjectPrefab;
  @input @allowUndefined ghostHandsPrefab: ObjectPrefab;
  @input @allowUndefined manikin: SceneObject;
  @input sounds: AudioTrackAsset[] = [];
  @input chestHeight: number = 22;
  @input stageDistance: number = 85;
  @input assumedEyeHeight: number = 150;
  @input useGroundSearch: boolean = true;

  // ---- public state (read by the LEAF scenario)
  public phase: Phase = "boot";
  public count = 0;
  public rate = 0;
  public inBand = 0;
  public bestStreak = 0;
  public streak = 0;
  public ghostAlpha = 0;
  public triageFirstTry = 0;
  public caseIndex = 0;
  public floorNote = "";

  private camera: SceneObject;
  private gen = 0;
  private time = 0;
  private sound: Record<string, AudioTrackAsset> = {};

  // world objects
  private chest: SceneObject;
  private ringMat: Material;
  private ring: SceneObject;
  private beatRing: SceneObject;
  private beatMat: Material;
  private ripples: { obj: SceneObject; mat: Material; t: number }[] = [];
  private bursts: { obj: SceneObject; mat: Material; t: number }[] = [];
  private target: SceneObject;
  private hover = false;
  private ghost: SceneObject;
  private ghostPress: SceneObject;
  private ghostMat: Material;
  private ghostTint = 0;
  private shellMat: Material;
  private chestVisual: RenderMeshVisual;
  private chestKick = 1;

  private readout: SceneObject;
  private countText: Text;
  private rateText: Text;
  private rhythmText: Text;
  private gaugeNeedle: SceneObject;
  private gaugeBandMat: Material;
  private showAgain: SceneObject;

  private instructor: SceneObject;
  private speakRing: SceneObject;
  private speakMat: Material;
  private caption: Text;

  private ink: { name: string; obj: SceneObject; mat: Material; path: vec3[][]; head?: [vec3, vec3]; t: number; hold: number; label?: Text }[] = [];

  private card: SceneObject;
  private cardHeader: Text;
  private cardTitle: Text;
  private cardBody: Text;
  private rowResp: Text;
  private rowBreath: Text;
  private cardFeedback: Text;
  private checkResp: SceneObject;
  private checkBreath: SceneObject;
  private choiceButtons: SceneObject[] = [];
  private choiceLabels: Text[] = [];
  private tryAgain: SceneObject;
  private cardShake = 0;
  private scanTime = -1;
  private scanBreathing = false;
  private scanObj: SceneObject;
  private scanMat: Material;
  private tapRing: SceneObject;
  private tapMat: Material;
  private tapTime = -1;

  private audio: Record<string, AudioComponent> = {};

  // compression timing
  private lastPress = -1;
  private intervals: number[] = [];
  private rateSum = 0;
  private rateN = 0;
  private beatClock = 0;
  private beatPulse = 0;
  private metronomeOn = false;
  private ghostMode: "off" | "demo" | "pace" = "off";
  private ghostDemoT = 0;
  private released = false;
  private lastVoiceAt = -10;
  private armsShown = false;
  private stageScale = 0;
  private arriveT = -1;
  private checked = { resp: false, breath: false };
  private triedThisCase = false;
  private caseSolved = false;

  private hitSession: HitTestSession = null;
  private startEye: vec3;
  private startFwd: vec3;
  private floorTimer = 0;

  onAwake(): void {
    ThemeService.getInstance().setTheme(System3);
    for (const s of this.sounds) if (s) this.sound[s.name.replace(/\.(wav|mp3)$/i, "")] = s;
    this.camera = this.findCamera();
    this.stage.enabled = false;
    this.build();
    this.createEvent("OnStartEvent").bind(() => this.startPlacement());
    this.createEvent("UpdateEvent").bind(() => this.update(getDeltaTime()));
  }

  // ================================================================ placement

  private findCamera(): SceneObject {
    const visit = (o: SceneObject): SceneObject => {
      if (o.getComponent("Component.Camera")) return o;
      for (let k = 0; k < o.getChildrenCount(); k++) { const f = visit(o.getChild(k)); if (f) return f; }
      return null;
    };
    for (let k = 0; k < global.scene.getRootObjectsCount(); k++) {
      const f = visit(global.scene.getRootObject(k));
      if (f) {
        if (!f.getComponent("Component.AudioListenerComponent")) f.createComponent("Component.AudioListenerComponent");
        return f;
      }
    }
    return null;
  }

  private startPlacement(): void {
    // Anchor to where the learner stood when the Lens started (not wherever they are once the floor is found).
    this.startEye = this.camera.getTransform().getWorldPosition();
    this.startFwd = this.flatForward();
    if (this.useGroundSearch) {
      try {
        const wq = require("LensStudio:WorldQueryModule") as WorldQueryModule;
        const options = HitTestSessionOptions.create();
        options.filter = true;
        this.hitSession = wq.createHitTestSessionWithOptions(options);
        this.hitSession.start();
        return;
      } catch (e) {
        this.useAssumedFloor("World Query unavailable");
        return;
      }
    }
    this.useAssumedFloor("Ground search off");
  }

  private searchGround(dt: number): void {
    this.floorTimer += dt;
    if (this.floorTimer > 1.5) {
      this.hitSession.stop();
      this.hitSession = null;
      this.useAssumedFloor("No ground hit");
      return;
    }
    const eye = this.camera.getTransform();
    const start = eye.getWorldPosition();
    const fwd = this.flatForward();
    const end = start.add(fwd.uniformScale(this.stageDistance * 1.4)).add(new vec3(0, -260, 0));
    this.hitSession.hitTest(start, end, (hit: WorldQueryHitTestResult | null) => {
      if (this.phase !== "boot" || !hit || !this.hitSession) return;
      const drop = start.y - hit.position.y;
      if (hit.normal.y < 0.85 || drop < 70 || drop > 220) return;
      this.hitSession.stop();
      this.hitSession = null;
      this.place(hit.position.y, "Floor found " + Math.round(drop) + " cm below eye");
    });
  }

  private useAssumedFloor(reason: string): void {
    const y = this.startEye.y - this.assumedEyeHeight;
    this.place(y, reason + ": floor assumed " + this.assumedEyeHeight + " cm below eye");
  }

  private flatForward(): vec3 {
    const look = this.camera.getTransform().getWorldRotation().multiplyVec3(new vec3(0, 0, -1));
    const flat = new vec3(look.x, 0, look.z);
    return flat.length < 0.01 ? new vec3(0, 0, -1) : flat.normalize();
  }

  private place(floorY: number, note: string): void {
    this.floorNote = note;
    print("First Response: " + note + " (floor y = " + floorY.toFixed(1) + ")");
    const eye = this.startEye;
    const fwd = this.startFwd;
    const at = new vec3(eye.x, floorY, eye.z).add(fwd.uniformScale(this.stageDistance));
    const t = this.stage.getTransform();
    t.setWorldPosition(at);
    // Stage +Z points back toward the learner, so they kneel at the manikin's right side.
    t.setWorldRotation(quat.lookAt(fwd.uniformScale(-1), vec3.up()));
    this.stage.enabled = true;
    this.beginArrival();
  }

  // ================================================================ build

  private mat(color: vec4, twoSided = true): Material {
    const m = this.guideMaterial.clone();
    m.mainPass.blendMode = BlendMode.Normal;
    m.mainPass.depthWrite = false;
    m.mainPass.twoSided = twoSided;
    m.mainPass.baseColor = color;
    return m;
  }

  private solid(parent: SceneObject, name: string, build: (g: Geo) => void, color: vec4, x = 0, y = 0, z = 0): { obj: SceneObject; mat: Material } {
    const obj = child(parent, name, x, y, z);
    const g = new Geo();
    build(g);
    const rmv = obj.createComponent("Component.RenderMeshVisual") as RenderMeshVisual;
    rmv.mesh = g.mesh();
    const m = this.mat(color);
    rmv.mainMaterial = m;
    return { obj, mat: m };
  }

  private text(parent: SceneObject, name: string, value: string, size: number, color: vec4, width = 40,
    x = 0, y = 0, z = 0, align = HorizontalAlignment.Center): Text {
    const host = child(parent, name, x, y, z);
    const t = host.createComponent("Component.Text") as Text;
    if (this.font) t.font = this.font;
    t.text = value;
    t.size = size;
    t.layoutRect = Rect.create(-width / 2, width / 2, -6, 6);
    t.horizontalAlignment = align;
    t.verticalAlignment = VerticalAlignment.Center;
    t.horizontalOverflow = HorizontalOverflow.Overflow;
    t.verticalOverflow = VerticalOverflow.Overflow;
    t.textFill.color = color;
    t.depthTest = false;
    t.twoSided = false;
    return t;
  }

  private button(parent: SceneObject, name: string, title: string, width: number, x: number, y: number, action: () => void): { host: SceneObject; label: Text } {
    const host = child(parent, name, x, y, 0.6);
    const b = host.createComponent(Button.getTypeName()) as Button;
    b.setVariant({ style: "Prism" });
    b.size = new vec3(width, 5.8, 1.2);
    const label = this.text(host, name + " Label", title, 70, WHITE, width, 0, 0, 0.9);
    b.onHoverEnter.add(() => this.play("sfx", "sfx_hover", 0.35));
    b.onTriggerUp.add(() => {
      if (!host.enabled || !host.getParent().isEnabledInHierarchy) return;
      this.play("ui", "sfx_select", 0.6);
      action();
    });
    return { host, label };
  }

  private audioAt(parent: SceneObject, name: string, x: number, y: number, z: number): AudioComponent {
    const o = child(parent, name, x, y, z);
    const a = o.createComponent("Component.AudioComponent") as AudioComponent;
    a.playbackMode = Audio.PlaybackMode.LowLatency;
    a.spatialAudio.enabled = true;
    a.spatialAudio.positionEffect.enabled = true;
    a.spatialAudio.distanceEffect.enabled = false;
    a.spatialAudio.directivityEffect.enabled = false;
    return a;
  }

  private play(channel: string, name: string, volume = 1): void {
    const a = this.audio[channel];
    const track = this.sound[name];
    if (!a || !track) return;
    if (a.isPlaying()) a.stop(false);
    a.audioTrack = track;
    a.volume = volume;
    a.play(1);
  }

  private build(): void {
    const s = this.stage;
    const H = this.chestHeight;

    // ---- chest: metronome ring, beat pulse, press ripples, the pinch target
    this.chest = child(s, "Chest Point", 0, H + 0.6, 0);
    const ring = this.solid(this.chest, "Metronome Ring", (g) => g.annulus(7.2, 8.4, 64), CYAN);
    this.ring = ring.obj; this.ringMat = ring.mat;
    const beat = this.solid(this.chest, "Beat Pulse", (g) => g.annulus(8.0, 8.8, 64), CYAN);
    this.beatRing = beat.obj; this.beatMat = beat.mat;
    // Heel-of-hand mark: a small dot pair showing exactly where the heel sits.
    this.solid(this.chest, "Hand Mark", (g) => g.annulus(0, 1.4, 24), WHITE);
    for (let k = 0; k < 3; k++) {
      const r = this.solid(this.chest, "Press Ripple " + k, (g) => g.annulus(6.5, 7.3, 48), GOLD);
      r.obj.enabled = false;
      this.ripples.push({ obj: r.obj, mat: r.mat, t: 1 });
    }
    for (let k = 0; k < 4; k++) {
      const b = this.solid(this.chest, "Finale Burst " + k, (g) => g.annulus(9, 10.4, 64), GOLD);
      b.obj.enabled = false;
      this.bursts.push({ obj: b.obj, mat: b.mat, t: -1 });
    }
    this.target = child(s, "Chest Target", 0, H + 4, 0);
    const col = this.target.createComponent("Physics.ColliderComponent") as ColliderComponent;
    const shape = Shape.createBoxShape();
    shape.size = new vec3(24, 12, 22);
    col.shape = shape;
    col.fitVisual = false;
    const inter = this.target.createComponent(Interactable.getTypeName()) as Interactable;
    inter.onHoverEnter.add(() => { this.hover = true; });
    inter.onHoverExit.add(() => { this.hover = false; });
    inter.onTriggerStart.add(() => this.compress());

    // ---- ghost hands (InteractionKit hand meshes drawn in the ghost material)
    // Ghost hands: saturated light cyan so they read on both the manikin and the floor.
    this.ghostMat = this.mat(new vec4(CYAN.x, CYAN.y, CYAN.z, 0));
    this.ghostMat.mainPass.twoSided = false;
    this.ghost = child(s, "Ghost Hands", 0, H, 0);
    this.ghostPress = child(this.ghost, "Ghost Press");
    this.shellMat = this.mat(new vec4(0.75, 0.97, 1, 0), false);
    this.shellMat.mainPass.blendMode = BlendMode.Add;
    if (this.ghostHandsPrefab) {
      // Life-size interlocked CPR grip (posed MPFB hands), origin at the heel of the lower hand.
      const hands = this.ghostHandsPrefab.instantiate(this.ghostPress);
      hands.name = "Ghost Grip";
      this.applyGhostMaterials(hands);
    } else {
      this.makeHand(this.ghostPress, "Ghost Hand Lower", this.rightHandRig, this.rightHandMesh, new vec3(0, 0, 0), true);
      this.makeHand(this.ghostPress, "Ghost Hand Upper", this.leftHandRig, this.leftHandMesh, new vec3(0, 2.6, 0), false);
    }
    if (this.manikin) this.chestVisual = this.findMorph(this.manikin, "Compress");
    this.ghost.enabled = false;

    // ---- rate readout, beyond the chest, facing the learner
    this.readout = child(s, "Rate Readout", 24, H + 24, -22);
    this.countText = this.text(this.readout, "Count Text", "0 / " + ROUND_COUNT, 150, WHITE, 40, 0, 8);
    this.rateText = this.text(this.readout, "Rate Text", "— / min", 90, SOFT, 40, 0, 1.6);
    this.rhythmText = this.text(this.readout, "Rhythm Status", "Pinch the chest", 90, CYAN, 44, 0, -4.2);
    // Gauge: 80..140 per minute across 30 cm, target band 100..120 highlighted.
    const gauge = child(this.readout, "Rate Gauge", 0, -8.2, 0);
    this.solid(gauge, "Gauge Track", (g) => g.roundRect(30, 0.9, 0.45), new vec4(0.7, 0.8, 1, 0.55));
    const band = this.solid(gauge, "Gauge Band", (g) => g.roundRect(10, 1.6, 0.6, 0.05), GREEN);
    this.gaugeBandMat = band.mat;
    this.text(gauge, "Gauge Low", "100", 64, SOFT, 8, -5, -2.2);
    this.text(gauge, "Gauge High", "120", 64, SOFT, 8, 5, -2.2);
    const needle = this.solid(gauge, "Gauge Needle", (g) => g.roundRect(0.9, 3.4, 0.4, 0.1), WHITE);
    this.gaugeNeedle = needle.obj;
    this.text(this.readout, "Timing Note", "Timing only · no depth measured", 80, WHITE, 46, 0, -12.4);
    this.showAgain = this.button(this.readout, "Show Me Again", "Show me again", 20, 0, -17.6, () => this.replayDemo()).host;
    this.readout.enabled = false;

    // ---- simulated remote instructor badge, above the head end
    this.instructor = child(s, "Remote Instructor", -30, 46, -26);
    const portrait = child(this.instructor, "Portrait", 0, 7.5, 0);
    portrait.getTransform().setLocalScale(new vec3(1.3, 1.3, 1.3));
    this.solid(portrait, "Portrait Disc", (g) => g.disc(4.6, 48), new vec4(0.35, 0.45, 0.75, 0.75));
    if (this.iconMaterial) {
      const icon = child(portrait, "Portrait Icon", 0, 0, 0.2);
      const img = icon.createComponent("Component.RenderMeshVisual") as RenderMeshVisual;
      const g = new Geo();
      g.vert(new vec3(-3.4, -3.4, 0), new vec3(0, 0, 1), 0, 0); g.vert(new vec3(3.4, -3.4, 0), new vec3(0, 0, 1), 1, 0);
      g.vert(new vec3(3.4, 3.4, 0), new vec3(0, 0, 1), 1, 1); g.vert(new vec3(-3.4, 3.4, 0), new vec3(0, 0, 1), 0, 1);
      g.tri(0, 1, 2); g.tri(0, 2, 3);
      img.mesh = g.mesh();
      const m = this.iconMaterial.clone();
      m.mainPass.depthWrite = false;
      m.mainPass.baseColor = WHITE;
      if (this.instructorIcon) m.mainPass.baseTex = this.instructorIcon;
      img.mainMaterial = m;
    }
    const sp = this.solid(portrait, "Speaking Ring", (g) => g.ringXY(5.0, 5.7, 64, 0.1), PINK);
    this.speakRing = sp.obj; this.speakMat = sp.mat;
    this.text(this.instructor, "Instructor Label", "SIMULATED REMOTE INSTRUCTOR", 62, PINK, 40, 0, -0.6);
    this.text(this.instructor, "Instructor Note", "scripted · synthetic voice", 54, SOFT, 40, 0, -3.8);
    this.caption = this.text(this.instructor, "Instructor Caption", "", 92, WHITE, 36, 0, -10.6);
    this.instructor.enabled = false;

    // ---- instructor ink (drawn in place)
    const C = new vec3(0, H + 1.2, 0);
    const arrowPath: vec3[] = [];
    for (let k = 0; k <= 16; k++) {
      const t = k / 16;
      arrowPath.push(new vec3(lerp(-17, -1.5, t), lerp(H + 32, H + 9, t) + Math.sin(t * Math.PI) * 5, lerp(-4, 0, t)));
    }
    this.addInk("Ink Arrow", [arrowPath], [new vec3(-1.5, H + 9, 0), new vec3(0.3, -1, 0)]);
    const circle: vec3[] = [];
    for (let k = 0; k <= 48; k++) {
      const a = -0.6 + Math.PI * 2.12 * k / 48;
      circle.push(new vec3(Math.cos(a) * 12.5, H + 1.6 + Math.sin(k * 0.9) * 0.3, Math.sin(a) * 11));
    }
    this.addInk("Ink Circle", [circle]);
    const arms: vec3[][] = [];
    for (let k = 0; k < 6; k++) arms.push([new vec3(0, H + 8 + k * 6.5, 4), new vec3(0, H + 12 + k * 6.5, 4)]);
    const armsInk = this.addInk("Ink Arms Line", arms);
    armsInk.label = this.text(armsInk.obj, "Ink Arms Label", "Keep arms straight\nshoulders over hands", 80, PINK, 44, 0, H + 51, 4);
    void C;

    // ---- triage scan visuals on the manikin
    const scan = this.solid(s, "Breath Scan", (g) => g.annulus(9, 10.5, 64), SKY, 0, H + 2, 0);
    this.scanObj = scan.obj; this.scanMat = scan.mat; this.scanObj.enabled = false;
    const tap = this.solid(s, "Shoulder Tap", (g) => g.annulus(6, 7.2, 48), PINK, -22, H + 1, 0);
    this.tapRing = tap.obj; this.tapMat = tap.mat; this.tapRing.enabled = false;

    // ---- drill card (title, triage, summary)
    this.card = child(s, "Drill Card", 10, 51, -24);
    this.solid(this.card, "Card Panel", (g) => g.roundRect(46, 56, 3, -0.4), PANEL);
    this.solid(this.card, "Card Edge", (g) => g.roundRect(46.8, 56.8, 3.3, -0.6), new vec4(0.55, 0.75, 1, 0.45));
    this.cardHeader = this.text(this.card, "Card Header", "", 60, CYAN, 44, 0, 24.4);
    this.cardTitle = this.text(this.card, "Card Title", "", 112, WHITE, 44, 0, 19.6);
    this.cardBody = this.text(this.card, "Card Body", "", 84, WHITE, 44, 0, 14.2);
    this.rowResp = this.text(this.card, "Row Responds", "", 84, WHITE, 44, 0, 9.4);
    this.rowBreath = this.text(this.card, "Row Breathing", "", 84, WHITE, 44, 0, 5.2);
    this.checkResp = this.button(this.card, "Tap And Shout", "Tap & shout", 20, -11, -9, () => this.checkResponsive()).host;
    this.checkBreath = this.button(this.card, "Check Breathing", "Check breathing", 20, 11, -9, () => this.checkBreathing()).host;
    for (let k = 0; k < 3; k++) {
      const b = this.button(this.card, "Choice " + (k + 1), "", 36, 0, -9 - k * 6.4, () => this.choose(k));
      this.choiceButtons.push(b.host); this.choiceLabels.push(b.label);
    }
    this.cardFeedback = this.text(this.card, "Card Feedback", "", 76, GREEN, 44, 0, -0.6);
    this.tryAgain = this.button(this.card, "Try Again", "Try again", 24, 0, -14, () => this.restart()).host;
    this.text(this.card, "Card Safety", "Training simulation · not medical advice", 62, SOFT, 44, 0, -25.2);
    this.card.enabled = false;

    // ---- always-on safety banner on the near edge of the mat, tilted up toward the learner
    const banner = child(s, "Safety Banner", -6, 3.5, 30);
    banner.getTransform().setLocalRotation(quat.angleAxis(-1.1, vec3.right()));
    this.solid(banner, "Banner Strip", (g) => g.roundRect(72, 10.4, 1.8, -0.2), new vec4(0.2, 0.3, 0.55, 0.65));
    this.text(banner, "Safety Line", "Training simulation · not medical advice\ncall your local emergency number", 72, WHITE, 84, 0, 0, 0.1);
    const tag = child(s, "Manikin Tag", 22, 3.2, 21);
    tag.getTransform().setLocalRotation(quat.angleAxis(-1.05, vec3.right()));
    this.text(tag, "Manikin Label", "TRAINING MANIKIN", 66, AMBER, 34, 0, 0, 0.1);

    // ---- AED trainer label on the case face
    if (this.aed) {
      const al = child(this.aed, "AED Label", 0, 15.5, 4.9);
      this.text(al, "AED Title", "AED TRAINER", 40, new vec4(0.1, 0.16, 0.3, 1), 20, 0, 1.6);
      this.text(al, "AED Note", "TRAINING DEVICE ONLY", 26, new vec4(0.1, 0.16, 0.3, 1), 20, 0, -1.4);
    }

    // ---- spatial audio sources
    this.audio.chest = this.audioAt(s, "Chest Sound", 0, H + 4, 0);
    this.audio.tick = this.audioAt(s, "Metronome Sound", 0, H + 2, 0);
    this.audio.voice = this.audioAt(this.instructor, "Instructor Voice", 0, 6, 0);
    this.audio.ink = this.audioAt(s, "Ink Sound", -10, H + 12, 0);
    this.audio.ui = this.audioAt(this.card, "Card Sound", 0, 0, 1);
    this.audio.sfx = this.audioAt(s, "Stage Sound", 0, 20, 0);
    this.audio.amb = this.audioAt(s, "Ambience", -20, 40, -20);
  }

  private addInk(name: string, paths: vec3[][], head?: [vec3, vec3]) {
    const obj = child(this.stage, name);
    const rmv = obj.createComponent("Component.RenderMeshVisual") as RenderMeshVisual;
    rmv.mesh = new Geo().mesh();
    const m = this.mat(PINK);
    rmv.mainMaterial = m;
    obj.enabled = false;
    const ink = { name, obj, mat: m, path: paths, head, t: -1, hold: 0, label: undefined as Text };
    this.ink.push(ink);
    return ink;
  }

  private makeHand(parent: SceneObject, name: string, rig: ObjectPrefab, mesh: ObjectPrefab, offset: vec3, lower: boolean): void {
    const holder = child(parent, name, offset.x, offset.y, offset.z);
    if (!rig || !mesh) return;
    rig.instantiateAsync(holder, (rigRoot: SceneObject) => {
      const t = rigRoot.getTransform();
      // Palm down on the sternum, fingers pointing across the chest away from the learner.
      const yaw = HAND_YAW + (lower ? HAND_YAW_R : HAND_YAW_L);
      t.setLocalRotation(quat.angleAxis(yaw, vec3.up()).multiply(quat.angleAxis(-Math.PI / 2, vec3.right())));
      t.setLocalPosition(lower ? HAND_POS_R : HAND_POS_L);
      mesh.instantiateAsync(rigRoot, (meshObj: SceneObject) => {
        const v = meshObj.getComponent("Component.RenderMeshVisual") as RenderMeshVisual;
        const skin = rigRoot.getComponent("Component.Skin") as Skin;
        if (v && skin) v.setSkin(skin);
        if (v) v.mainMaterial = this.ghostMat;
        meshObj.enabled = true;
        this.curl(rigRoot, lower ? 0.12 : 0.55);
      }, (e: string) => print("ghost hand mesh failed: " + e), () => {});
    }, (e: string) => print("ghost hand rig failed: " + e), () => {});
  }

  // Body in the translucent ghost material; the inward-facing inflated shell renders as a soft rim glow.
  // First lock needs 5 in-band compressions in a row; after a drift, 3 bring the gold back.
  private lockNeed(): number { return this.released ? 3 : LOCK_STREAK; }
  private isLocked(): boolean { return this.streak >= this.lockNeed(); }

  private applyGhostMaterials(root: SceneObject): void {
    const visuals = root.getComponents("Component.RenderMeshVisual") as RenderMeshVisual[];
    for (const v of visuals) {
      const shell = root.name.indexOf("Shell") >= 0;
      v.mainMaterial = shell ? this.shellMat : this.ghostMat;
      // Body draws first and writes depth, so the inside-out shell only shows past the body's silhouette (a rim).
      v.setRenderOrder(shell ? 2 : 1);
    }
    for (let i = 0; i < root.getChildrenCount(); i++) this.applyGhostMaterials(root.getChild(i));
  }

  private findMorph(root: SceneObject, shape: string): RenderMeshVisual {
    const visuals = root.getComponents("Component.RenderMeshVisual") as RenderMeshVisual[];
    for (const v of visuals) if (v.mesh && v.getBlendShapeNames().indexOf(shape) >= 0) return v;
    for (let i = 0; i < root.getChildrenCount(); i++) {
      const found = this.findMorph(root.getChild(i), shape);
      if (found) return found;
    }
    return undefined;
  }

  private curl(root: SceneObject, amount: number): void {
    const visit = (o: SceneObject) => {
      const m = o.name.toLowerCase().match(/^(index|mid|ring|pinky|thumb)-([0-3])$/);
      if (m) {
        const j = Number(m[2]);
        const a = m[1] === "thumb" ? (j >= 2 ? amount * 0.3 : 0) : (j >= 1 ? amount : 0);
        if (a !== 0) {
          const tr = o.getTransform();
          tr.setLocalRotation(tr.getLocalRotation().multiply(quat.angleAxis(a, vec3.right())));
        }
      }
      for (let k = 0; k < o.getChildrenCount(); k++) visit(o.getChild(k));
    };
    visit(root);
  }

  // ================================================================ flow

  private after(seconds: number, fn: () => void): void {
    const g = this.gen;
    const e = this.createEvent("DelayedCallbackEvent");
    e.bind(() => { if (g === this.gen) fn(); });
    e.reset(seconds);
  }

  private beginArrival(): void {
    this.phase = "arrive";
    this.arriveT = 0;
    this.play("sfx", "sfx_arrive", 0.8);
    if (this.sound.amb_room && this.audio.amb) {
      this.audio.amb.audioTrack = this.sound.amb_room;
      this.audio.amb.volume = 0.35;
      this.audio.amb.play(-1);
    }
    this.after(1.4, () => this.showTitle());
  }

  private showTitle(): void {
    this.phase = "title";
    this.cardMode("title");
    this.cardHeader.text = "TRAINING SIMULATION";
    this.cardTitle.text = "First Response";
    this.cardBody.text = "CPR rhythm & triage drill";
    this.rowResp.text = "Kneel beside the manikin";
    this.rowBreath.text = "";
    this.after(3.2, () => this.greet());
  }

  private greet(): void {
    this.phase = "greet";
    this.card.enabled = false;
    this.instructor.enabled = true;
    this.say("vo_greet", "Hi, I'm your simulated\ninstructor. Let's practise.");
    this.after(4.6, () => this.startDemo());
  }

  private startDemo(): void {
    this.phase = "demo";
    this.readout.enabled = true;
    this.showAgain.enabled = false;
    this.countText.text = "Watch the hands";
    this.rateText.text = "Target 100–120 / min";
    this.rhythmText.text = "Lower half of the breastbone";
    this.rhythmText.textFill.color = CYAN;
    this.say("vo_watch", "Heel of hand: lower half\nof the breastbone.");
    this.drawInk("Ink Circle", 0.2, 4.5);
    this.drawInk("Ink Arrow", 0.6, 4.0);
    this.metronomeOn = true;
    this.beatClock = 0;
    this.runGhostDemo();
    this.after(8.6, () => this.handOver());
  }

  private runGhostDemo(): void {
    this.ghostMode = "demo";
    this.ghostDemoT = 0;
    this.ghost.enabled = true;
    this.play("chest", "sfx_ghost", 0.7);
  }

  private handOver(): void {
    this.phase = "practice";
    this.ghostMode = "pace";
    this.countText.text = "0 / " + ROUND_COUNT;
    this.rateText.text = "— / min";
    this.rhythmText.text = "Your hands now";
    this.rhythmText.textFill.color = WHITE;
    this.showAgain.enabled = true;
    this.say("vo_yourturn", "Your hands now. Pinch the\nchest in time with the ring.");
  }

  private replayDemo(): void {
    if (this.phase !== "practice") return;
    this.runGhostDemo();
    this.ghostDemoT = 1.0; // skip the descent, show the rhythm again
    this.drawInk("Ink Circle", 0, 3.5);
    this.say("vo_watch", "Heel of hand: lower half\nof the breastbone.");
  }

  // One pinch = one compression. Only timing is measured.
  public compress(): void {
    if (this.phase !== "practice") return;
    const now = getTime();
    if (this.lastPress <= 0 || now - this.lastPress >= 0.2) this.chestKick = 0;
    if (this.lastPress > 0) {
      const dt = now - this.lastPress;
      if (dt < 0.2) return; // double-trigger guard
      if (dt > 2.0) this.intervals = [];
      else {
        this.intervals.push(dt);
        if (this.intervals.length > 4) this.intervals.shift();
      }
    }
    this.lastPress = now;
    this.count++;
    const rp = this.ripples.find((r) => r.t >= 1) || this.ripples[0];
    rp.t = 0; rp.obj.enabled = true;
    this.play("chest", ["sfx_press", "sfx_press2", "sfx_press3"][this.count % 3], 0.9);

    if (this.intervals.length >= 1) {
      const avg = this.intervals.reduce((a, b) => a + b, 0) / this.intervals.length;
      this.rate = Math.round(60 / avg);
      this.rateSum += this.rate; this.rateN++;
      const ok = this.rate >= TARGET_MIN && this.rate <= TARGET_MAX;
      if (ok) {
        this.inBand++; this.streak++;
        this.bestStreak = Math.max(this.bestStreak, this.streak);
        if (this.streak === this.lockNeed()) {
          this.play("sfx", "sfx_lock", 0.8);
          if (!this.released) {
            this.released = true;
            this.say("vo_good", "That's the rhythm.\nHold it there.");
          }
        }
      } else {
        if (this.isLocked()) this.play("sfx", "sfx_drift", 0.6);
        this.streak = 0;
        if (this.count >= 4 && this.time - this.lastVoiceAt > 7) {
          if (this.rate < TARGET_MIN) this.say("vo_faster", "A little faster:\n100–120 a minute.");
          else this.say("vo_slower", "Ease off a little.\nStay with the ring.");
        }
      }
    }
    this.renderReadout();
    if (this.count === 12 && !this.armsShown) {
      this.armsShown = true;
      this.say("vo_arms", "Keep your arms straight,\nshoulders over your hands.");
      this.drawInk("Ink Arms Line", 0, 5);
    }
    if (this.count >= ROUND_COUNT) this.finishPractice();
  }

  private renderReadout(): void {
    this.countText.text = this.count + " / " + ROUND_COUNT;
    if (this.count < 2) {
      this.rateText.text = "— / min";
      this.rhythmText.text = "Keep going";
      this.rhythmText.textFill.color = WHITE;
      return;
    }
    this.rateText.text = this.rate + " / min";
    if (this.rate < TARGET_MIN) { this.rhythmText.text = "Faster"; this.rhythmText.textFill.color = AMBER; }
    else if (this.rate > TARGET_MAX) { this.rhythmText.text = "Slower"; this.rhythmText.textFill.color = SKY; }
    else {
      this.rhythmText.text = this.isLocked() ? "Good rhythm · locked" : "Good rhythm";
      this.rhythmText.textFill.color = this.isLocked() ? GOLD : GREEN;
    }
  }

  private finishPractice(): void {
    this.phase = "practiceDone";
    this.ghostMode = "off";
    this.metronomeOn = false;
    this.showAgain.enabled = false;
    this.rhythmText.text = ROUND_COUNT + " compressions done";
    this.rhythmText.textFill.color = GOLD;
    this.play("sfx", "sfx_right", 0.8);
    this.after(2.2, () => this.startTriage());
  }

  private startTriage(): void {
    this.phase = "triage";
    this.readout.enabled = false;
    this.caseIndex = 0;
    this.triageFirstTry = 0;
    this.say("vo_triage", "Quick drill: three simulated\ncasualties. Check, then choose.");
    this.loadCase();
  }

  private loadCase(): void {
    const c = CASES[this.caseIndex];
    this.checked = { resp: false, breath: false };
    this.triedThisCase = false;
    this.caseSolved = false;
    this.cardMode("triage");
    this.cardHeader.text = "TRIAGE DRILL · SIMULATED STATES";
    this.cardTitle.text = c.title;
    this.cardBody.text = c.scene;
    this.rowResp.text = "Responds?  —";
    this.rowBreath.text = "Breathing normally?  —";
    this.rowResp.textFill.color = WHITE;
    this.rowBreath.textFill.color = WHITE;
    this.cardFeedback.text = "Check first, then choose";
    this.cardFeedback.textFill.color = SOFT;
    for (let k = 0; k < 3; k++) this.choiceLabels[k].text = c.choices[k];
    this.syncTriageButtons();
  }

  private syncTriageButtons(): void {
    const both = this.checked.resp && this.checked.breath;
    this.checkResp.enabled = !both;
    this.checkBreath.enabled = !both;
    for (const b of this.choiceButtons) b.enabled = both && !this.caseSolved;
  }

  public checkResponsive(): void {
    if (this.phase !== "triage" || this.checked.resp) return;
    const c = CASES[this.caseIndex];
    this.tapTime = 0;
    this.tapRing.enabled = true;
    this.play("ink", "sfx_draw", 0.6);
    this.checked.resp = true;
    this.rowResp.text = "Responds?  " + (c.responsive ? "YES · talks" : "NO");
    this.rowResp.textFill.color = c.responsive ? GREEN : CORAL;
    this.cardFeedback.text = this.checked.breath ? "Now choose" : "Now check breathing";
    this.syncTriageButtons();
  }

  public checkBreathing(): void {
    if (this.phase !== "triage" || this.checked.breath || this.scanTime >= 0) return;
    const c = CASES[this.caseIndex];
    this.scanTime = 0;
    this.scanBreathing = c.breathing;
    this.scanObj.enabled = true;
    this.cardFeedback.text = "Look, listen, feel…";
    this.after(2.0, () => {
      this.checked.breath = true;
      this.rowBreath.text = "Breathing normally?  " + (c.breathing ? "YES" : "NO");
      this.rowBreath.textFill.color = c.breathing ? GREEN : CORAL;
      this.cardFeedback.text = this.checked.resp ? "Now choose" : "Now tap & shout";
      this.syncTriageButtons();
    });
  }

  public choose(k: number): void {
    if (this.phase !== "triage" || this.caseSolved || !(this.checked.resp && this.checked.breath)) return;
    const c = CASES[this.caseIndex];
    if (k === c.right) {
      this.caseSolved = true;
      if (!this.triedThisCase) this.triageFirstTry++;
      this.cardFeedback.text = c.why;
      this.cardFeedback.textFill.color = GREEN;
      this.play("ui", "sfx_right", 0.8);
      this.say("vo_right", "Right call.");
      this.syncTriageButtons();
      this.after(3.2, () => {
        this.caseIndex++;
        if (this.caseIndex >= CASES.length) this.showSummary();
        else this.loadCase();
      });
    } else {
      this.triedThisCase = true;
      this.cardShake = 0.45;
      this.cardFeedback.text = c.wrong;
      this.cardFeedback.textFill.color = CORAL;
      this.play("ui", "sfx_wrong", 0.8);
      this.say("vo_wrong", "Not quite. Read the card\nand try again.");
    }
  }

  private showSummary(): void {
    this.phase = "summary";
    this.cardMode("summary");
    const avg = this.rateN > 0 ? Math.round(this.rateSum / this.rateN) : 0;
    const pct = this.count > 1 ? Math.round(100 * this.inBand / (this.count - 1)) : 0;
    this.cardHeader.text = "DRILL COMPLETE · TRAINING ONLY";
    this.cardTitle.text = this.count + " compressions";
    this.cardBody.text = "Average " + avg + " / min · " + pct + "% in 100–120";
    this.rowResp.text = "Best in-band streak  " + this.bestStreak;
    this.rowBreath.text = "Triage  " + this.triageFirstTry + " / " + CASES.length + " first try";
    this.rowResp.textFill.color = GOLD;
    this.rowBreath.textFill.color = this.triageFirstTry === CASES.length ? GREEN : AMBER;
    this.cardFeedback.text = "";
    this.say("vo_finale", "Drill complete. In a real\nemergency, call your number.");
    // Finale: four gold bursts 0.28 s apart with a rising tone, on the chest.
    this.play("sfx", "sfx_finale", 0.9);
    for (let k = 0; k < 4; k++) this.after(k * 0.28, () => { const b = this.bursts[k]; b.t = 0; b.obj.enabled = true; });
  }

  public restart(): void {
    this.gen++;
    this.count = 0; this.rate = 0; this.inBand = 0; this.streak = 0; this.bestStreak = 0;
    this.intervals = []; this.lastPress = -1; this.rateSum = 0; this.rateN = 0;
    this.released = false; this.armsShown = false; this.triageFirstTry = 0; this.caseIndex = 0;
    for (const i of this.ink) { i.t = -1; i.obj.enabled = false; }
    this.card.enabled = false;
    this.scanTime = -1; this.scanObj.enabled = false;
    this.startDemo();
  }

  private cardMode(mode: "title" | "triage" | "summary"): void {
    this.card.enabled = true;
    const tri = mode === "triage";
    this.checkResp.enabled = tri;
    this.checkBreath.enabled = tri;
    for (const b of this.choiceButtons) b.enabled = false;
    this.cardFeedback.getSceneObject().enabled = mode !== "title";
    this.tryAgain.enabled = mode === "summary";
  }

  private say(clip: string, caption: string): void {
    this.lastVoiceAt = this.time;
    this.caption.text = caption;
    this.play("voice", clip, 1);
  }

  private drawInk(name: string, delay: number, hold: number): void {
    const ink = this.ink.find((i) => i.name === name);
    if (!ink) return;
    this.after(delay, () => {
      ink.t = 0; ink.hold = hold; ink.obj.enabled = true;
      this.play("ink", "sfx_draw", 0.55);
    });
  }

  // ================================================================ per-frame

  private update(dt: number): void {
    this.time += dt;
    if (this.phase === "boot") {
      if (this.hitSession) this.searchGround(dt);
      return;
    }
    // Arrival: the stage grows in with a soft overshoot.
    if (this.arriveT >= 0 && this.arriveT < 1) {
      this.arriveT = Math.min(1, this.arriveT + dt / 1.1);
      const s = Math.max(0.001, easeOutBack(this.arriveT));
      this.stage.getTransform().setLocalScale(new vec3(s, s, s));
    }

    this.updateMetronome(dt);
    this.updateGhost(dt);
    this.updateRings(dt);
    this.updateInk(dt);
    this.updateTriageFx(dt);
    this.faceLearner(this.readout, 0);
    this.faceLearner(this.instructor, 0);
    this.faceLearner(this.card, this.cardShake > 0 ? Math.sin(this.cardShake * 60) * 0.06 * (this.cardShake / 0.45) : 0);
    if (this.cardShake > 0) this.cardShake = Math.max(0, this.cardShake - dt);

    // Speaking ring pulses while the instructor's line plays.
    const speaking = this.audio.voice && this.audio.voice.isPlaying();
    const sp = speaking ? 1 + 0.08 * Math.sin(this.time * 14) : 1;
    this.speakRing.getTransform().setLocalScale(new vec3(sp, sp, 1));
    this.speakMat.mainPass.baseColor = new vec4(PINK.x, PINK.y, PINK.z, speaking ? 1 : 0.45);

    // Gauge needle (80..140 per minute over 30 cm).
    if (this.readout.enabled) {
      const r = this.rate > 0 ? this.rate : 110;
      const x = Math.max(-15, Math.min(15, (r - 110) / 60 * 30));
      const np = this.gaugeNeedle.getTransform().getLocalPosition();
      this.gaugeNeedle.getTransform().setLocalPosition(new vec3(lerp(np.x, x, Math.min(1, dt * 10)), 0, 0));
      this.gaugeBandMat.mainPass.baseColor = this.isLocked() ? GOLD : new vec4(GREEN.x, GREEN.y, GREEN.z, 0.85);
    }
  }

  private faceLearner(o: SceneObject, roll: number): void {
    if (!o || !o.enabled) return;
    const t = o.getTransform();
    const to = this.camera.getTransform().getWorldPosition().sub(t.getWorldPosition());
    const flat = new vec3(to.x, 0, to.z);
    if (flat.length < 1) return;
    // Yaw toward the learner, tipped back a little so the text faces down-looking eyes.
    const yaw = quat.lookAt(flat.normalize(), vec3.up());
    const tilt = Math.atan2(to.y, flat.length) * 0.6;
    t.setWorldRotation(yaw.multiply(quat.angleAxis(-tilt, vec3.right())).multiply(quat.angleAxis(roll, vec3.forward())));
  }

  private updateMetronome(dt: number): void {
    if (!this.metronomeOn) {
      this.beatPulse = Math.max(0, this.beatPulse - dt * 3);
    } else {
      this.beatClock += dt;
      if (this.beatClock >= BEAT) {
        this.beatClock -= BEAT;
        this.beatPulse = 1;
        this.play("tick", "sfx_tick", this.phase === "practice" ? 0.45 : 0.6);
      } else {
        this.beatPulse = Math.max(0, this.beatPulse - dt * 4);
      }
    }
    const locked = this.isLocked() && this.phase === "practice";
    const out = this.phase === "practice" && this.count >= 2 && (this.rate < TARGET_MIN || this.rate > TARGET_MAX);
    let base = locked ? GOLD : out ? (this.rate < TARGET_MIN ? AMBER : SKY) : CYAN;
    if (this.phase === "summary") base = GOLD;
    const glow = this.hover && this.phase === "practice" ? 0.25 : 0;
    this.ringMat.mainPass.baseColor = mix(base, WHITE, glow + 0.2 * this.beatPulse);
    const showRing = this.phase === "demo" || this.phase === "practice" || this.phase === "practiceDone" || this.phase === "summary";
    this.ring.enabled = showRing;
    this.beatRing.enabled = showRing && this.metronomeOn;
    const s = 1 + 0.35 * (1 - this.beatPulse);
    this.beatRing.getTransform().setLocalScale(new vec3(s, 1, s));
    this.beatMat.mainPass.baseColor = new vec4(base.x, base.y, base.z, 0.9 * this.beatPulse);
    if (this.phase === "summary") this.ring.getTransform().setLocalRotation(quat.angleAxis(this.time * 0.8, vec3.up()));
  }

  // Ghost hands: demo (descend, press with the beat, lift and fade), then pace (adaptive opacity).
  private updateGhost(dt: number): void {
    let target = 0;
    let lift = 0;
    if (this.ghostMode === "demo") {
      this.ghostDemoT += dt;
      const t = this.ghostDemoT;
      const descend = smooth(t / 1.0);
      lift = (1 - descend) * 22;
      target = GHOST_MAX * smooth(t / 0.6);
      if (t > 1.0 + BEAT * 10) {
        const out = smooth((t - 1.0 - BEAT * 10) / 1.0);
        lift = out * 14;
        target = GHOST_MAX * (1 - out);
        if (out >= 1) {
          this.ghostMode = this.phase === "practice" ? "pace" : "off";
          this.ghostAlpha = 0;
        }
      }
    } else if (this.ghostMode === "pace") {
      const idle = this.lastPress > 0 && getTime() - this.lastPress > 2.5;
      const out = this.count >= 3 && (this.rate < TARGET_MIN || this.rate > TARGET_MAX);
      if (this.count === 0) target = 0.3;
      else if (out || idle) target = 0.55;
      else if (this.released) target = 0;
      else target = 0.08;
    }
    const k = target > this.ghostAlpha ? 3 : 1.5;
    this.ghostAlpha += (target - this.ghostAlpha) * Math.min(1, dt * k);
    if (this.ghostMode !== "demo" && this.ghostAlpha < 0.01) this.ghostAlpha = target === 0 ? 0 : this.ghostAlpha;
    this.ghost.enabled = this.ghostAlpha > 0.01;
    // Press in time with the metronome: quick down, slower up (visual pacing only).
    const phase = this.beatClock / BEAT;
    const press = phase < 0.35 ? smooth(phase / 0.35) : 1 - smooth((phase - 0.35) / 0.65);
    const pressing = this.metronomeOn && (this.ghostMode === "pace" || (this.ghostMode === "demo" && this.ghostDemoT > 1.0));
    const ghostDip = pressing ? press * PRESS_CM : 0;
    this.ghostPress.getTransform().setLocalPosition(new vec3(0, lift - ghostDip, 0));
    // The chest gives under the learner's own compressions (and under the ghost during the demo).
    this.chestKick = Math.min(1, this.chestKick + dt / 0.32);
    const kick = this.chestKick < 0.3 ? smooth(this.chestKick / 0.3) : 1 - smooth((this.chestKick - 0.3) / 0.7);
    const demoDip = this.ghostMode === "demo" && pressing ? press * this.ghostAlpha / GHOST_MAX : 0;
    const dip = Math.max(this.chestKick < 1 ? kick : 0, demoDip);
    if (this.chestVisual) this.chestVisual.setBlendShapeWeight("Compress", dip);
    // Gold tint while the learner is locked in (the ghost "agrees" with you), cyan otherwise.
    const goldTarget = this.isLocked() ? 1 : 0;
    this.ghostTint += (goldTarget - this.ghostTint) * Math.min(1, dt * 3);
    const c = mix(CYAN, GOLD, this.ghostTint);
    const body = mix(c, WHITE, 0.3);
    this.ghostMat.mainPass.baseColor = new vec4(body.x, body.y, body.z, this.ghostAlpha * 0.78);
    const r = mix(new vec4(0.75, 0.97, 1, 1), GOLD, this.ghostTint);
    const rim = this.ghostAlpha * 0.18;
    this.shellMat.mainPass.baseColor = new vec4(r.x * rim, r.y * rim, r.z * rim, 1);
  }

  private updateRings(dt: number): void {
    for (const r of this.ripples) {
      if (r.t >= 1) { r.obj.enabled = false; continue; }
      r.t = Math.min(1, r.t + dt / 0.5);
      const s = 1 + r.t * 0.9;
      r.obj.getTransform().setLocalScale(new vec3(s, 1, s));
      const col = this.isLocked() ? GOLD : this.rate >= TARGET_MIN && this.rate <= TARGET_MAX ? GREEN : WHITE;
      r.mat.mainPass.baseColor = new vec4(col.x, col.y, col.z, 0.9 * (1 - r.t));
    }
    for (const b of this.bursts) {
      if (b.t < 0) continue;
      b.t += dt / 1.2;
      if (b.t >= 1) { b.t = -1; b.obj.enabled = false; continue; }
      const s = 1 + easeOutBack(b.t) * 2.6;
      b.obj.getTransform().setLocalScale(new vec3(s, 1, s));
      b.obj.getTransform().setLocalPosition(new vec3(0, b.t * 10, 0));
      b.mat.mainPass.baseColor = new vec4(GOLD.x, GOLD.y, GOLD.z, 1 - b.t);
    }
  }

  private updateInk(dt: number): void {
    for (const i of this.ink) {
      if (i.t < 0) continue;
      i.t += dt;
      const draw = clamp01(i.t / 0.8);
      const fade = i.t > 0.8 + i.hold ? clamp01((i.t - 0.8 - i.hold) / 0.6) : 0;
      if (fade >= 1) { i.t = -1; i.obj.enabled = false; continue; }
      if (draw < 1 || i.t - dt < 0.8 + 0.05) {
        const g = new Geo();
        const n = i.path.length;
        for (let k = 0; k < n; k++) {
          const local = clamp01(draw * n - k);
          if (local > 0) g.tube(i.path[k], 0.45, local);
        }
        if (i.head && draw >= 1) g.cone(i.head[0], i.head[1], 3.2, 1.6);
        (i.obj.getComponent("Component.RenderMeshVisual") as RenderMeshVisual).mesh = g.mesh();
      }
      i.mat.mainPass.baseColor = new vec4(PINK.x, PINK.y, PINK.z, 1 - fade);
      if (i.label) {
        i.label.getSceneObject().enabled = draw >= 1;
        i.label.textFill.color = new vec4(PINK.x, PINK.y, PINK.z, 1 - fade);
        this.faceLearner(i.label.getSceneObject(), 0);
      }
    }
  }

  private updateTriageFx(dt: number): void {
    if (this.scanTime >= 0) {
      this.scanTime += dt;
      const t = this.scanTime;
      const rise = this.scanBreathing ? 3.5 * (0.5 - 0.5 * Math.cos(t * Math.PI * 2 / 1.6)) : 0;
      this.scanObj.getTransform().setLocalPosition(new vec3(0, this.chestHeight + 2 + rise, 0));
      this.scanMat.mainPass.baseColor = new vec4(SKY.x, SKY.y, SKY.z, 0.8 * (1 - clamp01((t - 2.2) / 0.6)));
      if (t > 2.8) { this.scanTime = -1; this.scanObj.enabled = false; }
    }
    if (this.tapTime >= 0) {
      this.tapTime += dt;
      const s = 1 + this.tapTime * 1.4;
      this.tapRing.getTransform().setLocalScale(new vec3(s, 1, s));
      this.tapMat.mainPass.baseColor = new vec4(PINK.x, PINK.y, PINK.z, 1 - clamp01(this.tapTime / 0.9));
      if (this.tapTime > 0.9) { this.tapTime = -1; this.tapRing.enabled = false; }
    }
  }
}
