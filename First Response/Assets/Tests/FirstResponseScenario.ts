import { Interactable } from "InteractionKit.lspkg/Components/Interaction/Interactable/Interactable";
import { DefaultLeafInteractor } from "Leaf.lspkg/Interactors/interactor/DefaultLeafInteractor";
import { findInteractableByName } from "Leaf.lspkg/Interactors/InteractableUtils";
import { Scenario } from "Leaf.lspkg/Scenarios/scenario/Scenario";
import { expect } from "Leaf.lspkg/Utils/common/Expect";
import { findSceneObjectByName, sleep } from "Leaf.lspkg/Utils/common/Utils";
import { FirstResponse } from "../Scripts/FirstResponse";

// Full First Response drill: arrival -> ghost demo and handover -> compressions at ~110/min ->
// adaptive ghost (fades when locked in, returns when slow) -> instructor ink at 12 -> finish 30 ->
// triage (3 cases, one wrong choice) -> summary with finale burst -> Try again.

const TAG = "[FirstResponseScenario] ";
const FAST_MS = 545; // ~110 per minute
const SLOW_MS = 1000; // ~60 per minute
const ROUND = 30;

function log(msg: string): void {
  print(TAG + msg);
}

function nowMs(): number {
  return getTime() * 1000;
}

function object(name: string): SceneObject {
  const target = findSceneObjectByName(name);
  if (!target) throw new Error("Missing scene object: " + name);
  return target;
}

function text(name: string): string {
  const target = object(name).getComponent("Component.Text") as Text;
  if (!target) throw new Error("Missing text component: " + name);
  return target.text;
}

function control(name: string): Interactable {
  const target = findInteractableByName(name, undefined, true);
  if (!target) throw new Error("Missing enabled control: " + name);
  return target;
}

function textsUnder(root: SceneObject, out: Text[] = []): Text[] {
  const comps = root.getComponents("Component.Text") as Text[];
  for (const c of comps) out.push(c);
  for (let k = 0; k < root.getChildrenCount(); k++) textsUnder(root.getChild(k), out);
  return out;
}

async function until(label: string, check: () => boolean, limitMs = 6000, stepMs = 100): Promise<void> {
  const start = nowMs();
  while (nowMs() - start < limitMs) {
    if (check()) return;
    await sleep(stepMs);
  }
  if (check()) return;
  throw new Error("Timed out after " + limitMs + " ms waiting for " + label);
}

@component
export class FirstResponseScenario extends Scenario {
  async run(): Promise<void> {
    const hand = new DefaultLeafInteractor();
    const host = object("First Response");
    const fr = host.getComponent(FirstResponse.getTypeName()) as FirstResponse;
    if (!fr) throw new Error("Missing FirstResponse component on 'First Response'");

    let t0 = nowMs();
    const elapsed = () => (nowMs() - t0) / 1000;

    const press = async (name: string) => {
      await until(name + " enabled", () => !!findInteractableByName(name, undefined, true));
      await hand.trigger(control(name));
    };

    // ---- compression scheduler: pinches by absolute time so trigger latency does not accumulate.
    let chest: Interactable | undefined;
    let lastScheduled = -1;
    const pressTimes: number[] = [];
    let armsSeen = false;
    let countAt12 = -1;
    const sample = () => {
      if (fr.count >= 12 && countAt12 < 0) countAt12 = nowMs();
      if (fr.count >= 12 && object("Ink Arms Line").enabled) armsSeen = true;
    };
    const waitUntilMs = async (at: number) => {
      sample();
      while (nowMs() < at) {
        await sleep(Math.min(50, Math.max(1, at - nowMs())));
        sample();
      }
    };
    const pinch = async (spacing: number) => {
      if (!chest) chest = control("Chest Target");
      const now = nowMs();
      let at = lastScheduled < 0 ? now : lastScheduled + spacing;
      if (at < now - 30) {
        log("pinch scheduler behind by " + Math.round(now - at) + " ms (trigger slower than spacing); resyncing");
        at = now;
      }
      await waitUntilMs(at);
      lastScheduled = at;
      const before = fr.count;
      pressTimes.push(nowMs());
      await hand.trigger(chest);
      if (fr.phase === "practice" || fr.phase === "practiceDone") {
        expect(fr.count, "pinch " + (before + 1) + " counted once").toBe(before + 1);
      }
      sample();
    };
    const measuredInterval = (last: number) => {
      const n = Math.min(last, pressTimes.length - 1);
      if (n < 1) return 0;
      return (pressTimes[pressTimes.length - 1] - pressTimes[pressTimes.length - 1 - n]) / n;
    };

    // C1 Arrival: stage placed and grown in, labeled manikin, always-on safety line.
    log("C1 start, phase = " + fr.phase);
    const early = fr.phase === "boot" || fr.phase === "arrive" || fr.phase === "title" || fr.phase === "greet";
    if (fr.phase === "boot") {
      await until("phase leaves boot", () => fr.phase !== "boot", 6000);
    }
    log("C1 phase left boot at " + elapsed().toFixed(2) + " s -> " + fr.phase);
    expect(text("Manikin Label")).toBe("TRAINING MANIKIN");
    const safety = text("Safety Line");
    expect(safety.indexOf("not medical advice") >= 0, "safety line says not medical advice: " + safety).toBeTruthy();
    expect(safety.indexOf("emergency number") >= 0, "safety line says emergency number: " + safety).toBeTruthy();
    await until("stage scale ~1", () => Math.abs(fr.stage.getTransform().getLocalScale().x - 1) < 0.03, 6000, 50);
    expect(fr.stage.enabled, "stage visible").toBeTruthy();
    log("C1 PASS arrival: stage scale " + fr.stage.getTransform().getLocalScale().x.toFixed(3) + " at " + elapsed().toFixed(2) + " s");

    if (!early) {
      // The Lens was already past the intro when LEAF started: restart the drill so the demo is observed fresh.
      log("C1 note: Lens already in phase '" + fr.phase + "'; calling restart() and timing C2 from here");
      fr.restart();
      t0 = nowMs();
    }

    // C2 Signature moment: ghost hands demo on the sternum, then "Your hands now" within 30 s.
    await until("phase demo", () => fr.phase === "demo", 30000 - (nowMs() - t0));
    log("C2 demo at " + elapsed().toFixed(2) + " s");
    let maxDemoAlpha = 0;
    await until(
      "ghost hands visible in demo (ghostAlpha > 0.3)",
      () => {
        maxDemoAlpha = Math.max(maxDemoAlpha, fr.ghostAlpha);
        return fr.phase === "demo" && object("Ghost Hands").enabled && fr.ghostAlpha > 0.3;
      },
      4000,
      50,
    );
    expect(object("Ghost Hands").enabled, "ghost hands shown during demo").toBeTruthy();
    expect(fr.ghostAlpha, "ghost alpha during demo").toBeGreaterThan(0.3);
    await until("Ink Circle drawn during demo", () => object("Ink Circle").enabled, 3000, 50);
    log("C2 ghost alpha " + fr.ghostAlpha.toFixed(2) + ", Ink Circle on");
    await until("phase practice", () => fr.phase === "practice", 30000 - (nowMs() - t0));
    expect(text("Rhythm Status")).toBe("Your hands now");
    const handover = elapsed();
    expect(handover, "signature moment within 30 s").toBeLessThan(30);
    log("C2 PASS signature: 'Your hands now' at " + handover.toFixed(2) + " s");

    // C5 (labels) Simulated remote instructor badge is labeled and captioned.
    expect(object("Remote Instructor").enabled, "instructor badge visible").toBeTruthy();
    expect(text("Instructor Label")).toBe("SIMULATED REMOTE INSTRUCTOR");
    expect(text("Instructor Caption").length, "instructor caption non-empty").toBeGreaterThan(0);
    log("C5 badge: caption '" + text("Instructor Caption").replace("\n", " ") + "'");

    // C3 Compression coaching: pinch the chest at ~110/min.
    for (let k = 0; k < 8; k++) await pinch(FAST_MS);
    // A single late frame on a loaded machine can push one interval out of the 4-beat window;
    // a learner would simply keep going, so allow up to 3 more steady pinches to settle in band.
    for (let extra = 0; (fr.rate < 100 || fr.rate > 120) && extra < 3; extra++) await pinch(FAST_MS);
    const c3Interval = measuredInterval(4);
    log("C3 count " + fr.count + ", rate " + fr.rate + "/min, measured interval " + c3Interval.toFixed(0) + " ms");
    expect(fr.count, "8-11 pinches counted").toBeWithinRange(8, 11);
    expect(text("Count Text")).toBe(fr.count + " / " + ROUND);
    expect(fr.rate, "rate near 110 (measured interval " + c3Interval.toFixed(0) + " ms)").toBeWithinRange(92, 128);
    const status3 = text("Rhythm Status");
    expect(status3.indexOf("Good rhythm") === 0, "Rhythm Status starts with Good rhythm: '" + status3 + "' (rate " + fr.rate + ", interval " + c3Interval.toFixed(0) + " ms)").toBeTruthy();
    expect(text("Rate Text")).toBe(fr.rate + " / min");
    const readoutTexts = textsUnder(object("Rate Readout"));
    for (const t of readoutTexts) {
      if (t.text.toLowerCase().indexOf("depth") >= 0) {
        expect(t.text, "only the timing note mentions depth (" + t.getSceneObject().name + ")").toBe("Timing only · no depth measured");
      }
    }
    expect(text("Timing Note")).toBe("Timing only · no depth measured");
    for (const t of textsUnder(fr.stage)) {
      if (t.text.toLowerCase().indexOf("depth") >= 0) {
        expect(t.getSceneObject().name, "no depth claim anywhere on stage: '" + t.text + "'").toBe("Timing Note");
      }
    }
    log("C3 PASS coaching: '" + status3 + "', " + readoutTexts.length + " readout texts checked for depth claims");

    // C4 Adaptive ghost: fades once locked in, returns when the rate drops.
    for (let extra = 0; fr.streak < 5 && extra < 4; extra++) await pinch(FAST_MS);
    expect(fr.streak, "locked in (streak >= 5), interval " + measuredInterval(4).toFixed(0) + " ms").toBeGreaterThan(4);
    let faded = fr.ghostAlpha < 0.1;
    const fadeStart = nowMs();
    while (!faded && nowMs() - fadeStart < 3000 && fr.count < 14) {
      await pinch(FAST_MS);
      faded = fr.ghostAlpha < 0.1;
    }
    if (!faded) {
      await until("ghost fades below 0.1 while locked", () => fr.ghostAlpha < 0.1, Math.max(200, 3000 - (nowMs() - fadeStart)), 50);
    }
    expect(fr.ghostAlpha, "ghost faded while locked in").toBeLessThan(0.1);
    expect(text("Rhythm Status").indexOf("Good rhythm") === 0, "still in band: " + text("Rhythm Status")).toBeTruthy();
    log("C4 locked: streak " + fr.streak + ", ghostAlpha " + fr.ghostAlpha.toFixed(3) + " at count " + fr.count);

    // Make sure count 12 (instructor arms ink) happens inside the fast section before slowing down.
    while (fr.count < 12) await pinch(FAST_MS);

    for (let k = 0; k < 4; k++) await pinch(SLOW_MS);
    log("C4 slow: count " + fr.count + ", rate " + fr.rate + "/min, measured interval " + measuredInterval(3).toFixed(0) + " ms");
    expect(text("Rhythm Status")).toBe("Faster");
    await until("ghost returns above 0.3 when slow", () => fr.ghostAlpha > 0.3, 2000, 50);
    log("C4 PASS adaptive ghost: returned to " + fr.ghostAlpha.toFixed(2) + " after slowing");

    // C5 Instructor ink: the arms line was drawn at count 12.
    sample();
    expect(armsSeen, "Ink Arms Line enabled after compression 12").toBeTruthy();
    expect(text("Ink Arms Label").indexOf("Keep arms straight") === 0, "arms note text").toBeTruthy();
    log("C5 PASS instructor: label, caption and arms ink (seen " + (armsSeen ? "yes" : "no") + ")");

    // Finish the round at ~110/min; the ghost should fade again once back in band.
    let refaded = false;
    while (fr.count < ROUND && fr.phase === "practice") {
      await pinch(FAST_MS);
      if (fr.phase === "practice" && fr.count >= 20 && fr.streak >= 3 && fr.ghostAlpha < 0.1) refaded = true; // re-lock after a drift needs 3 in band
    }
    expect(fr.count, "full round counted").toBe(ROUND);
    expect(refaded, "ghost faded again after returning to band").toBeTruthy();
    log("C4 ghost faded again back in band: " + refaded + "; best streak " + fr.bestStreak + ", in band " + fr.inBand);
    await until("phase triage", () => fr.phase === "triage", 5000);

    // C6 Triage drill: check first, wrong choice explained in place, then right choices.
    const solveCase = async (index: number, right: string, wrongFirst?: string) => {
      await until("case " + (index + 1) + " loaded", () => fr.caseIndex === index && fr.phase === "triage" && text("Card Feedback") === "Check first, then choose", 6000);
      expect(object("Choice 1").enabled, "choices hidden before checks (case " + (index + 1) + ")").toBeFalsy();
      expect(findInteractableByName("Choice 2", undefined, true), "no enabled choice before checks").toBe(undefined);
      await press("Tap And Shout");
      expect(text("Row Responds").indexOf("Responds?") === 0, "responds row updated").toBeTruthy();
      await press("Check Breathing");
      await sleep(2300);
      await until("breathing check result (case " + (index + 1) + ")", () => text("Row Breathing").indexOf("—") < 0, 2000);
      log("C6 case " + (index + 1) + ": '" + text("Row Responds") + "' / '" + text("Row Breathing") + "'");
      if (wrongFirst) {
        await press(wrongFirst);
        const fb = text("Card Feedback");
        expect(fb.indexOf("start CPR") >= 0, "wrong-choice explanation: '" + fb + "'").toBeTruthy();
        expect(fr.phase).toBe("triage");
        expect(fr.caseIndex, "still on the same case after a wrong choice").toBe(index);
        log("C6 wrong choice explained: '" + fb.replace("\n", " ") + "'");
      }
      await press(right);
      const ok = text("Card Feedback");
      expect(ok.indexOf("Right call") === 0, "right-choice confirmation: '" + ok + "'").toBeTruthy();
    };
    await until("triage case 1 ready", () => fr.caseIndex === 0, 3000);
    // Case 1: no response, not breathing.
    await until("case 1 loaded", () => text("Card Feedback") === "Check first, then choose", 3000);
    expect(object("Choice 1").enabled, "choices hidden before checks").toBeFalsy();
    await press("Tap And Shout");
    expect(text("Row Responds").indexOf("NO") >= 0, "case 1 does not respond: " + text("Row Responds")).toBeTruthy();
    await press("Check Breathing");
    await sleep(2300);
    await until("case 1 breathing result", () => text("Row Breathing").indexOf("—") < 0, 2000);
    await press("Choice 1"); // "Wait and watch" is wrong
    const fb1 = text("Card Feedback");
    expect(fb1.indexOf("start CPR") >= 0, "wrong-choice explanation: '" + fb1 + "'").toBeTruthy();
    expect(fr.phase).toBe("triage");
    expect(fr.caseIndex, "still on case 1 after a wrong choice").toBe(0);
    log("C6 case 1 wrong choice explained: '" + fb1.replace("\n", " ") + "'");
    await press("Choice 2"); // "Call · start CPR"
    const ok1 = text("Card Feedback");
    expect(ok1.indexOf("Right call") === 0, "right-choice confirmation: '" + ok1 + "'").toBeTruthy();
    // Case 2: breathing, no response -> recovery position. Case 3: responds and breathes -> stay.
    await solveCase(1, "Choice 3");
    await solveCase(2, "Choice 1");
    await until("phase summary", () => fr.phase === "summary", 6000);
    log("C6 PASS triage: first-try " + fr.triageFirstTry + " / 3");

    // C7 Summary with finale burst, then Try again.
    let burstSeen = false;
    const summaryAt = nowMs();
    while (nowMs() - summaryAt < 1000 && !burstSeen) {
      burstSeen = object("Finale Burst 0").enabled;
      if (!burstSeen) await sleep(30);
    }
    expect(burstSeen, "finale burst within 1 s of summary").toBeTruthy();
    expect(text("Card Title")).toBe(ROUND + " compressions");
    const breathRow = text("Row Breathing");
    expect(breathRow.indexOf("2 / 3 first try") >= 0, "triage score row: '" + breathRow + "'").toBeTruthy();
    log("C7 summary: '" + text("Card Body") + "' | '" + text("Row Responds") + "' | '" + breathRow + "'");
    await press("Try Again");
    await until("restart to demo", () => fr.phase === "demo", 3000);
    expect(fr.count, "count reset").toBe(0);
    log("C7 PASS summary and Try again; scenario total " + elapsed().toFixed(1) + " s");
  }
}
