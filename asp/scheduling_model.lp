on_machine(I,M) :- operation(I,_,M,_).

% ===== Decision: for every pair of operations sharing a machine, =====
% ===== choose which one comes first (classical disjunctive pair) =====
{ before(I,K) } :- operation(I,_,M,_), operation(K,_,M,_), I < K.
machine_prec(I,K) :- before(I,K).
machine_prec(K,I) :- operation(I,_,M,_), operation(K,_,M,_), I < K, not before(I,K).

% ===== Combined precedence graph: fixed job arcs + chosen machine arcs =====
prec(I,K) :- precedes_job(I,K).
prec(I,K) :- machine_prec(I,K).

% ===== Transitive closure and cycle check =====
reach(I,K) :- prec(I,K).
reach(I,K) :- reach(I,L), prec(L,K).
:- reach(I,I).

#show machine_prec/2.
