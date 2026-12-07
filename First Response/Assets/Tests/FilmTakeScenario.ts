import { Interactable } from "InteractionKit.lspkg/Components/Interaction/Interactable/Interactable";
import { DefaultLeafInteractor } from "Leaf.lspkg/Interactors/interactor/DefaultLeafInteractor";
import { findInteractableByName } from "Leaf.lspkg/Interactors/InteractableUtils";
import { Scenario } from "Leaf.lspkg/Scenarios/scenario/Scenario";
import { findSceneObjectByName, sleep } from "Leaf.lspkg/Utils/common/Utils";
import { FirstResponse } from "../Scripts/FirstResponse";

// Film take driver (not a test): plays the operator script in devpost/film/edit-list.md §0 with
// steady, human-paced input so one continuous window-only recording can be taken. It hides the
// LEAF on-screen log so the take shows only the Lens. Event-driven: every step waits on the
// Lens's own state rather than wall-clock guesses.

const TAG = "[FilmTake] ";
const STEADY_MS = 545; // 110 per minute, one per ring tick
const DRIFT_MS = 800; // 75 per minute: the drift beat
const RECOVER_MS = 520; // 115 per minute
const CLICK_GAP_MS = 1300; // pause between triage clicks so a viewer can read

function log(msg: string): void {
  print(TAG + "L " + getTime().toFixed(2) + " " + msg);
}

function nowMs(): number {
  return getTime() * 1000;
}

function text(name: string): string {
  const o = findSceneObjectByName(name);
  const t = o ? (o.getComponent("Component.Text") as Text) : null;
  return t ? t.text : "";
}

async function until(check: () => boolean, limitMs: number, stepMs = 50): Promise<boolean> {
  const start = nowMs();
  while (nowMs() - start < limitMs) {
    if (check()) return true;
    await sleep(stepMs);
  }
  return check();
}

@component
export class FilmTakeScenario extends Scenario {
  private hideOverlay(): void {
    const cam = findSceneObjectByName("LeafDebugUICamera");
    if (!cam) return;
    const c = cam.getComponent("Component.Camera") as Camera;
    if (c && c.enabled) c.enabled = false;
    if (cam.enabled) cam.enabled = false;
  }

  async run(): Promise<void> {
    // Keep the LEAF overlay off for the whole take: the Logger re-enables its root on every log.
    this.hideOverlay();
    const hider = this.createEvent("LateUpdateEvent");
    hider.bind(() => this.hideOverlay());

    const hand = new DefaultLeafInteractor();
    const host = findSceneObjectByName("First Response");
    const fr = host.getComponent(FirstResponse.getTypeName()) as FirstResponse;
    const caption = () => text("Instructor Caption");

    const press = async (name: string) => {
      await until(() => !!findInteractableByName(name, undefined, true), 8000);
      const it = findInteractableByName(name, undefined, true) as Interactable;
      log("press " + name);
      await hand.trigger(it);
    };

    let chest: Interactable | undefined;
    let last = -1;
    const pinch = async (spacing: number) => {
      if (!chest) chest = findInteractableByName("Chest Target", undefined, true) as Interactable;
      let at = last < 0 ? nowMs() : last + spacing;
      if (at < nowMs() - 30) at = nowMs();
      while (nowMs() < at) await sleep(Math.min(20, Math.max(1, at - nowMs())));
      last = at;
      await hand.trigger(chest);
    };

    const round = async (drift: boolean) => {
      last = -1;
      if (!drift) {
        while (fr.count < 30 && fr.phase === "practice") await pinch(STEADY_MS);
        return;
      }
      while (fr.count < 17) await pinch(STEADY_MS);
      log("round 1: drift from pinch 18");
      const driftStart = nowMs();
      while (fr.count < 27 && caption().indexOf("A little faster") !== 0 && nowMs() - driftStart < 12000) await pinch(DRIFT_MS);
      log("round 1: heard '" + caption().split("\n")[0] + "' at count " + fr.count + "; recovering");
      while (fr.count < 30 && fr.phase === "practice") await pinch(RECOVER_MS);
    };

    log("start, phase " + fr.phase);
    // Hands off through arrival, title, greeting and the ghost demo.
    await until(() => fr.phase === "practice", 40000);
    log("'Your hands now'");
    await sleep(4400); // let the line finish
    await round(true);
    log("round 1 done: count " + fr.count);

    await until(() => fr.phase === "triage" && text("Card Feedback") === "Check first, then choose", 12000);
    await sleep(1500);
    // Case 1: a wrong first choice (Recovery position), explained in place, then the right call.
    await press("Tap And Shout");
    await sleep(CLICK_GAP_MS);
    await press("Check Breathing");
    await until(() => text("Row Breathing").indexOf("—") < 0, 4000);
    await sleep(CLICK_GAP_MS);
    await press("Choice 3");
    await sleep(4000);
    await press("Choice 2");
    // Case 2: Call · recovery position. Case 3: Stay · reassure · ask.
    const solve = async (index: number, right: string) => {
      await until(() => fr.caseIndex === index && text("Card Feedback") === "Check first, then choose", 8000);
      await sleep(1000);
      await press("Tap And Shout");
      await sleep(CLICK_GAP_MS);
      await press("Check Breathing");
      await until(() => text("Row Breathing").indexOf("—") < 0, 4000);
      await sleep(CLICK_GAP_MS);
      await press(right);
    };
    await solve(1, "Choice 3");
    await solve(2, "Choice 1");

    await until(() => fr.phase === "summary", 8000);
    log("summary: " + text("Card Body"));
    await sleep(6500 + 5500); // the instructor's line, then hold on the numbers
    await press("Try Again");

    await until(() => fr.phase === "practice", 20000);
    log("round 2 'Your hands now'");
    await sleep(2000);
    await round(false);
    log("round 2 done: count " + fr.count);
    await sleep(5000);
    log("take complete");
  }
}
