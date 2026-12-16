graph [
    comment "Semantic Algebraic Brain — cognitive fold topology. Nodes are folds, edges are XCFE-legal transitions. Phase is the fold's position on the unit circle (radians / pi). Aligned to relational-ops.v1.1 phase vocabulary."
    directed 1
    id 100
    label "SAB"
    schema "sab.v1"
    node_role "fold"
    topology_mutable 0
    binding_policy "external"
    input_binding "runtime.sab.semantic_graph"
    parameter_binding "runtime.sab.fold_weights"
    state_binding "runtime.sab.phase"
    execution_policy "host_authorized"

    node [ id 0  label "Pop"  role "fold" phase 0.0     phase_tag "@Pop"  operator "fold.perceive"    state_ref "runtime.sab.semantic_graph[Pop]" ]
    node [ id 1  label "Wo"   role "fold" phase 0.3333  phase_tag "@Wo"   operator "fold.represent"   state_ref "runtime.sab.semantic_graph[Wo]" ]
    node [ id 2  label "Yax"  role "fold" phase 0.6667  phase_tag "@Yax"  operator "fold.plan"        state_ref "runtime.sab.semantic_graph[Yax]" ]
    node [ id 3  label "Sek"  role "fold" phase 1.0     phase_tag "@Sek"  operator "fold.transform"   state_ref "runtime.sab.semantic_graph[Sek]" ]
    node [ id 4  label "Chen" role "fold" phase 1.3333  phase_tag "@Chen" operator "fold.evaluate"    state_ref "runtime.sab.semantic_graph[Chen]" ]
    node [ id 5  label "Xul"  role "fold" phase 1.6667  phase_tag "@Xul"  operator "fold.consolidate" state_ref "runtime.sab.semantic_graph[Xul]" ]

    edge [ source 0 target 1 label "perceive_to_represent"   verb "@related_to" edge_role "transition" gate "xcfe_legal" dispatch "host_authorized" ]
    edge [ source 1 target 2 label "represent_to_plan"       verb "@related_to" edge_role "transition" gate "xcfe_legal" dispatch "host_authorized" ]
    edge [ source 2 target 3 label "plan_to_transform"       verb "@related_to" edge_role "transition" gate "xcfe_legal" dispatch "host_authorized" ]
    edge [ source 3 target 4 label "transform_to_evaluate"   verb "@related_to" edge_role "transition" gate "xcfe_legal" dispatch "host_authorized" ]
    edge [ source 4 target 5 label "evaluate_to_consolidate" verb "@related_to" edge_role "transition" gate "xcfe_legal" dispatch "host_authorized" ]
    edge [ source 5 target 0 label "consolidate_to_perceive" verb "@related_to" edge_role "transition" gate "xcfe_legal" dispatch "host_authorized" ]
]
