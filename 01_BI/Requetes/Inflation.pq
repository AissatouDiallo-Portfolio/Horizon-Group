// Aissatou Diallo / Horizon Group
let
    Grille = Table.FromList(List.Numbers(-10,31), Splitter.SplitByNothing(), {"Points"}),
    Resultat = Table.TransformColumnTypes(Grille,{{"Points",Int64.Type}})
in
    Resultat
