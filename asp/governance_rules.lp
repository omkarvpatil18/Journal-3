%====================================================
% Severity scoring
%====================================================

severity(E,S) :-
    event(E,Type), event_type_weight(Type,W1),
    affected_machine(E,M), machine_criticality(M,W2),
    due_proximity(E,W3),
    S = W1 + W2 + W3.

%====================================================
% Interpretation-stage governance (A2)
%
% violates_availability(E) is an INPUT fact here, computed by the
% decode stage from current_order/3 (Section 3.4.1), not derived
% within this rule set.
%====================================================

decision(E, interpretation, replan) :-
    stage(E, interpretation),
    severity(E,S),
    threshold(interpretation,T),
    S >= T.

decision(E, interpretation, replan) :-
    stage(E, interpretation),
    violates_availability(E).

decision(E, interpretation, continue) :-
    stage(E, interpretation),
    not violates_availability(E),
    severity(E,S),
    threshold(interpretation,T),
    S < T.

%====================================================
% Execution-governance-stage decision (A5)
%====================================================

decision(E, execution_governance, human_approval) :-
    stage(E, execution_governance),
    severity(E,S),
    threshold(execution_governance,T),
    S >= T.

decision(E, execution_governance, autonomous) :-
    stage(E, execution_governance),
    severity(E,S),
    threshold(execution_governance,T),
    S < T.

#show decision/3.
