import { Check, CircleAlert, OctagonX } from "lucide-react";
import type { Decision } from "../types/api";

const labels: Record<Decision, string> = {
  allowed: "Allowed",
  warning: "Needs attention",
  blocked: "Blocked",
};

export function DecisionBadge({ decision }: { decision: Decision }) {
  const Icon = decision === "allowed" ? Check : decision === "blocked" ? OctagonX : CircleAlert;
  return (
    <span className={`decision-badge ${decision}`}>
      <Icon size={15} aria-hidden="true" />
      {labels[decision]}
    </span>
  );
}
