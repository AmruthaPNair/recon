import { BookOpenCheck } from "lucide-react";
import type { Policy } from "../types/api";

export function PolicyCard({ policy }: { policy: Policy }) {
  return (
    <article className="policy-card">
      <div className="policy-icon"><BookOpenCheck size={17} /></div>
      <div>
        <h3>{policy.title}</h3>
        <p>{policy.rule}</p>
        <small>{policy.details}</small>
      </div>
    </article>
  );
}
