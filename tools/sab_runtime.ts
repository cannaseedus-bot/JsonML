import { readFileSync } from "node:fs";

export type SabFold = {
  id: number;
  label: string;
  phase: number;
  phaseTag: string;
  operator: string;
};

export type SabEdge = {
  source: number;
  target: number;
  label: string;
  verb: string;
  gate: string;
  dispatch: string;
};

export type SabState = {
  cycle: number;
  phase: string;
  phaseTag: string;
  focus: unknown;
  operator: string;
};

export type FoldHandler = (state: SabState, input: unknown) => unknown;

const NODE_RE = /node\s*\[\s*id\s+(\d+)\s+label\s+"([^"]+)"\s+role\s+"[^"]+"\s+phase\s+([\d.]+)\s+phase_tag\s+"([^"]+)"\s+operator\s+"([^"]+)"/g;
const EDGE_RE = /edge\s*\[\s*source\s+(\d+)\s+target\s+(\d+)\s+label\s+"([^"]+)"\s+verb\s+"([^"]+)"\s+edge_role\s+"[^"]+"\s+gate\s+"([^"]+)"\s+dispatch\s+"([^"]+)"/g;

export class SabRuntime {
  readonly folds = new Map<number, SabFold>();
  readonly edges: SabEdge[] = [];
  private handlers = new Map<string, FoldHandler>();

  static fromGml(path: string): SabRuntime {
    const runtime = new SabRuntime();
    const text = readFileSync(path, "utf8");
    for (const match of text.matchAll(NODE_RE)) {
      runtime.folds.set(Number(match[1]), {
        id: Number(match[1]), label: match[2], phase: Number(match[3]),
        phaseTag: match[4], operator: match[5],
      });
    }
    for (const match of text.matchAll(EDGE_RE)) {
      runtime.edges.push({ source: Number(match[1]), target: Number(match[2]), label: match[3], verb: match[4], gate: match[5], dispatch: match[6] });
    }
    return runtime;
  }

  register(operator: string, handler: FoldHandler): void {
    this.handlers.set(operator, handler);
  }

  cycle(input: unknown, cycle = 0): SabState[] {
    const states: SabState[] = [];
    let current = this.folds.get(0);
    if (!current) throw new Error("SAB has no Pop fold");
    for (let step = 0; step < this.folds.size; step++) {
      const edge = this.edges.find((candidate) => candidate.source === current!.id);
      if (!edge || edge.gate !== "xcfe_legal" || edge.dispatch !== "host_authorized") {
        throw new Error(`unauthorized SAB transition at ${current.label}`);
      }
      const state: SabState = { cycle, phase: current.label, phaseTag: current.phaseTag, focus: input, operator: current.operator };
      const handler = this.handlers.get(current.operator);
      state.focus = handler ? handler(state, input) : input;
      states.push(state);
      current = this.folds.get(edge.target);
      if (!current) throw new Error(`missing SAB target node ${edge.target}`);
    }
    return states;
  }
}
