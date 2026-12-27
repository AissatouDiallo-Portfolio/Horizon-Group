// Aissatou Diallo / Horizon Group
let
    Brut = Table.FromList({1..18},Splitter.SplitByNothing(),{"Pas"}),
    Rangs = Table.TransformColumnTypes(Brut,{{"Pas",Int64.Type}}),
    Libelles = Table.AddColumn(Rangs,"Echeance",each "M" & Text.PadStart(Text.From([Pas]),2,"0"),type text),
    Trimestre = Table.AddColumn(Libelles,"Trimestre",each "T" & Text.From(Number.RoundUp([Pas]/3)),type text)
in
    Trimestre
