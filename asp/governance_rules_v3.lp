%====================================================================
% Governance rules v3 (V1.0 revision). Identical to v2 except one rule,
% fixed BEFORE the held-out test (LA21-LA25, TA04, TA05):
%   structural events (rush orders) are now REPAIRED (new operations
%   appended, then local search); REBUILD is used only as a fallback when
%   the repaired ordering cannot be made feasible (repair_infeasible(E)).
% Reason: on the 13 development instances, repair beat rebuild for rush
% orders at matched budgets (mean +8.1% vs +9.8% makespan).
%
% (v2 header follows)
%
% Changes from governance_rules.lp:
%  * exactly one severity score per event: machine criticality is the
%    MAXIMUM over the affected machines (0 if none), and due_proximity
%    defaults to 0, so rush orders and multi-machine events are scored;
%  * three interpretation outcomes instead of two:
%      continue - keep the active schedule unchanged
%      repair   - local refinement of the active (right-shifted) schedule
%      rebuild  - new ASP solve over the remaining operations, then
%                 refinement (used when the operation set changes)
%  * degrades(E): input fact from the decode stage, true if right-shifting
%    the active schedule raises its makespan; a feasible but worse schedule
%    now triggers repair (R2.5).
%
% Input facts:  event(E,Type), event_class(Type,timing|structural),
%   affected_machine(E,M), machine_criticality(M,W), event_type_weight(Type,W),
%   due_proximity(E,W), threshold(Stage,T), stage(E,Stage),
%   violates_availability(E), degrades(E)
%====================================================================

%--- severity -------------------------------------------------------
has_machine(E) :- affected_machine(E,_).
crit(E,C) :- event(E,_), has_machine(E),
             C = #max{ W,M : affected_machine(E,M), machine_criticality(M,W) }.
crit(E,0) :- event(E,_), not has_machine(E).

has_due(E) :- due_proximity(E,_).
due(E,W)  :- due_proximity(E,W).
due(E,0)  :- event(E,_), not has_due(E).

severity(E,S) :- event(E,Type), event_type_weight(Type,W1),
                 crit(E,W2), due(E,W3), S = W1 + W2 + W3.

%--- interpretation stage (A2): continue / repair / rebuild ---------
structural(E) :- event(E,Type), event_class(Type,structural).

trigger(E,severity)     :- severity(E,S), threshold(interpretation,T), S >= T.
trigger(E,availability) :- violates_availability(E).
trigger(E,degradation)  :- degrades(E).
triggered(E) :- trigger(E,_).

decision(E,interpretation,rebuild)  :- stage(E,interpretation), structural(E), repair_infeasible(E).
decision(E,interpretation,repair)   :- stage(E,interpretation), structural(E), not repair_infeasible(E).
decision(E,interpretation,repair)   :- stage(E,interpretation), not structural(E), triggered(E).
decision(E,interpretation,continue) :- stage(E,interpretation), not structural(E), not triggered(E).

%--- execution-governance stage (A5): who authorises ----------------
decision(E,execution_governance,human_approval) :-
    stage(E,execution_governance), severity(E,S),
    threshold(execution_governance,T), S >= T.
decision(E,execution_governance,autonomous) :-
    stage(E,execution_governance), severity(E,S),
    threshold(execution_governance,T), S < T.

%--- integrity: exactly one outcome per stage ------------------------
:- stage(E,St), #count{ O : decision(E,St,O) } != 1.

#show decision/3.
#show severity/2.
#show trigger/2.
