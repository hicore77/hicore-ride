// 0.357.1: Passen die vorberechneten Dateien (netpre.bin, huelle_dolo.bin) noch zum Spielcode? Muss vor dem Veröffentlichen „eingesetzt“ zeigen, sonst rechnet der erste Start alles neu.
// W=zittau AFTER=tschluessel_snip.js node tstartprobe.js   (net: "eingesetzt", schilder: "ok")   und   W=dolo AFTER=tschluessel_snip.js node tstartprobe.js   (huelle: "vorberechnet eingesetzt")
(()=>({ver:HR_VER, net:NETPRE.st, netSpiel:NETPRE.key(), netDatei:NETPRE.hdr&&NETPRE.hdr.key, schilder:NETPRE.sig, huelle:HULLC.info()}))()
