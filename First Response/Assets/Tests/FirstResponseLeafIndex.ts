import { scenariosIndex } from "Leaf.lspkg/Scenarios/decorator/ScenarioIndexDecorator";
import { ScenarioMetadata } from "Leaf.lspkg/Scenarios/scenario/ScenarioMetadata";
import { FirstResponseScenario } from "./FirstResponseScenario";
import { FilmTakeScenario } from "./FilmTakeScenario";

@component
export class FirstResponseLeafIndex extends BaseScriptComponent {
  @scenariosIndex
  static scenariosIndex: ScenarioMetadata[] = [
    { id: "first_response_drill", typename: FirstResponseScenario.getTypeName() },
    { id: "first_response_film_take", typename: FilmTakeScenario.getTypeName() },
  ];
}
