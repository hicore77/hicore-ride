# Namen, Startorte, Beschreibungen der 50 Runden -> namenwahl.json, start.json (nächster Punkt der Runde zum Startort)
import json,sys,math,numpy as np
T='''zit_10|Rund um den Olbersdorfer See|Pethau|Am Ufer entlang, am Schaufelrad vorbei und durch den Wald an der Olbersdorfer Höhe
zit_20|Lückendorfer Wald und Kristýna-See|Hartau|Eichgraben, Geldstein, Binis Hüttl, Waldwege bei Lückendorf, am See Kristýna vorbei und durch Hartau
zit_30|Kammweg im Zittauer Gebirge|Eichgraben|Fast nur Waldwege: Petrovice, Johannisbrunnen, Kammloch, Sudetenblick und Scharfenstein
zit_40|Olbersdorfer See und Scharfenstein|Pethau|Olbersdorfer See, Binis Hüttl, Scharfenstein, Kammloch, Hain, Johannisstein und Grundbachsee
zit_50|Rund um die Lausche|Pethau|Olbersdorfer See, Scharfenstein, Mařenice, Horní Světlá, Lausche, Rabenstein und Bertsdorf
zit_60|Landberg, Hain und Lausche|Pethau|Olbersdorfer See, Johannisstein, Mařenice, Horní Světlá, Lausche, Lindeberg und Landberg
zit_70|Scharfenstein und Forstenberg|Bertsdorf|Hain, Kammloch, Scharfenstein, Olbersdorfer See, Bertsdorf, Spitzkunnersdorf und Forstenberg
zit_80|Herrnhut und Lausche|Pethau|Großhennersdorf, Herrnhut, Niederoderwitz, Lindeberg, Lausche, Rabenstein und Grundbachsee
zit_90|Große Grenzrunde|Pethau|Olbersdorfer See, Rabenstein, Horní Světlá, Jedlová, Krásná Lípa, Rauchberg, Neusalza-Spremberg, Kottmarsdorf und Landberg
zit_100|Vom Scharfenstein zum Kottmar|Jonsdorf|Hain, Scharfenstein, Olbersdorfer See, Kottmar, Neusalza-Spremberg, Neuleutersdorf, Spitzkunnersdorf und Forstenberg
goe_10|Berzdorfer See von oben|Schönau-Berzdorf auf dem Eigen|Waldwege am Fuchsberg mit Blick auf den See, hinunter ans Ufer und am Lausitzblick vorbei
goe_20|Charlottenhof und Emmerichswalde|Kunnersdorf|Felder und Wald nördlich von Görlitz: Kunnersdorf, Charlottenhof, Emmerichswalde und Klein-Krauscha
goe_30|Königshainer Berge|Liebstein|Schwalbenberg, Firstensteinkuppe, Hochstein, Thiemendorf, Wacheberge und Ober Rengersdorf
goe_40|Berzdorfer See und Jauernick|Weinhübel|Am See entlang, Neuberzdorfer Höhe, Fuchsberg, Jauernick-Buschbach und Pfaffendorf
goe_50|Hochstein und Mengelsdorf|Reichenbach|Mengelsdorf, Hochstein, Firstensteinkuppe, Wacheberge, Liebstein, Ebersbach und Königshain
goe_60|Rund um die Königshainer Berge|Königshufen|Charlottenhof, Emmerichswalde, Kodersdorf, Ullersdorf, Rabenstein, Mengelsdorf, Hochstein und Liebstein
goe_70|Königshainer Berge und Berzdorfer See|Biesnitz|Berzdorfer See, Fuchsberg, Gersdorf, Hochstein, Wacheberge, Liebstein und Ebersbach
goe_80|Altstadt, Berge und Neiße|Altstadt|Görlitzer Altstadt, Emmerichswalde, Kodersdorf, Hochstein, Jauernick-Buschbach, Berzdorfer See und an der Neiße zurück
goe_90|Hohe Dubrau und Folgeteich|Königshufen|Liebstein, Thiemendorf, Nieder Seifersdorf, Hohe Dubrau, Ober Prauske, Diehsa, Folgeteich, Kodersdorf und Emmerichswalde
goe_100|Talsperre Quitzdorf|Königshain|Liebstein, Ober Rengersdorf, Schäferteich, Diehsa, Talsperre Quitzdorf, Dubrauke, Hohe Dubrau und Thiemendorf
loe_10|Stille Waldrunde|Buschschenkhäuser|Fast nur Waldwege im großen Wald nördlich von Berthelsdorf
loe_20|Seidelberg und Dürrhennersdorf|Dürrhennersdorf|Dürrhennersdorf, Galgenberg, Fichtelberg, Fuchslöcherberg, Neusalza-Spremberg und Seidelberg
loe_30|Dürrhennersdorf und Kottmar|Obercunnersdorf|Großer Weinberg, Kottmarsdorf, Dürrhennersdorf, Oberlausitzer Blick und Waldwege am Kottmar
loe_40|Zwei Cunnersdorfer und Herrnhut|Niedercunnersdorf|Niedercunnersdorf, Sonneberg, Wolfsberg, Berthelsdorf, Herrnhut, Obercunnersdorf und Kottmarsdorf
loe_50|Cunewalde und Grenzwald|Cunewalde|Lauba, Neuschönberg, Neusalza-Spremberg, Waldwege an der Grenze, Oppach und Beiersdorf
loe_60|Schafberg, Beiersdorf, Kottmar|Löbau|Oelsa, Großdehsa, Schafberg, Cunewalde, Beiersdorf, Fuchslöcherberg, Kottmar und Obercunnersdorf
loe_70|Schafberg und Pielitzhöhe|Löbau|Großdehsa, Schafberg, Rachlau, Pielitzhöhe, Halbendorf, Neusalza-Spremberg, Kottmarsdorf und Herrnhut
loe_80|Von Löbau nach Šluknov|Löbau|Obercunnersdorf, Fuchslöcherberg, Valdek, Lichtenberg, Šluknov, Neusalza-Spremberg, Dürrhennersdorf und Lawalde
loe_90|Von Löbau zum Stausee Sohland|Löbau|Obercunnersdorf, Wacheberg, Šluknov, Spitzberg, Kinderberg, Stausee Sohland und Neusalza-Spremberg
loe_100|Große Oberlausitzrunde|Großschweidnitz|Kemnitz, Berthelsdorf, Herrnhut, Niederoderwitz, Lindeberg, Spitzkunnersdorf, Leutersdorf, Neueibau und Lawalde
bau_10|Am Kleinen Picho|Dretschen|Dretschen, Kapellenberg, Sora und der Kleine Picho mit Aussicht auf Bautzen
bau_20|Teichrunde|Malschwitz|An den Teichen bei Malschwitz und Niedergurig entlang, Briesing, Großdubrau, Brehmen und Sdier
bau_30|Bergrücken über Cunewalde|Cunewalde|Schafberg, Sornßig, Wuischke, Rachlau, Pielitzhöhe und Schönberg
bau_40|Grenzwald bei Steinigtwolmsdorf|Wilthen|Tautewalde, Ringenhain, Goldberg, Linzberg, Almhütte, Honzahütte, Höllenhübel und Weifa
bau_50|Oberland und Kinderberg|Schirgiswalde|Halbendorf, Potsberg, Hohberg, Spitzberg, Kinderberg, Petersberg, Ringenhain und Steinigtwolmsdorf
bau_60|Von Gaußig ins Böhmische|Gaußig|Kapellenberg, Tautewalde, Lärchenberg, Steinberg, Lipová, Goldberg und Linzberg
bau_70|Teiche und Heide bis Quitzdorf|Niedergurig|Teiche bei Malschwitz und Guttau, Olbasee, Diehsa, Talsperre Quitzdorf, Groß Radisch und Baruth
bau_80|Große Oberlandrunde|Bautzen|Doberschau, Gaußig, Neukirch, Linzberg, Kinderberg, Šluknov, Neusalza-Spremberg, Cunewalde und Pielitzhöhe
bau_90|Oberland und Wolfstein|Großpostwitz|Pielitzhöhe, Cunewalde, Beiersdorf, Neusalza-Spremberg, Valdek, Wolfstein, Vilémov, Höllenhübel und Schirgiswalde
bau_100|Quitzdorf und Pielitzhöhe|Kubschütz|Drehsa, Belgern, Dubrauke, Talsperre Quitzdorf, Weißenberg, Strohmberg, Rachlau und Pielitzhöhe
hhu_10|Berthelsdorfer Waldrunde|Berthelsdorf|Von Berthelsdorf über Feldwege in den Wald und wieder zurück, fast ohne Straße
hhu_20|Rund um den Kottmar|Kottmarhäuser|Kottmarhäuser, Fichtelberg, Galgenberg, Kottmarsdorf und Großer Weinberg
hhu_30|Herrnhut und Bernstadt|Herrnhut|Strahwalde, Julienstein, Bernstadt, Heideberg, Neundorf und an den Skulpturen am Hengstberg vorbei
hhu_40|Oderwitz und Forstenberg|Euldorf|Euldorf, Töpferberg, Oderwitz, Steinberg, Lindeberg, Spitzkunnersdorf und Forstenberg
hhu_50|Schlegelberg und Neundorf|Herrnhut|Ruppersdorf, Oberseifersdorf, Schanzberg, Aussicht am Schlegelberg, Schlegel, Dittersbach und Neundorf
ebe_10|Waldrunde am Schwarzen Teich|Sonneberg|Nur Wald- und Wiesenwege an der Grenze: Sonneberg, Schwarzer Teich und Wünscheteich
ebe_20|Taubenheim und Hopfenberg|Taubenheim/Spree|Taubenheim, Hopfenberg, Grenzwald und an Waldteichen vorbei
ebe_30|Grenzwald ohne Straße|Ebersbach|Rund 30 km Wald- und Feldwege fast ohne Straße, bis Harrachov und Šluknov
ebe_40|Kottmar und Herrnhut|Kottmarsdorf|Fichtelberg, Oberlausitzer Blick, Kottmarhäuser, Obercunnersdorf, Herrnhut, Hengstberg und Ruppersdorf
ebe_50|Wolfsberg und Böhmische Mühle|Šluknov|Valdek, Rauchberg, Wolfsberg, Brtníky, Böhmische Mühle, Weifberg, Hantschberg und Lichtenberg'''
Q='/home/user/hicore-ride/quelle/'; O=[(x[1],x[2],x[3]) for x in json.load(open(Q+'regionen/nord/orte.json'))]
for q in json.load(open(Q+'zg2/schilder.json'))['pl']:
    n=[v for v in q if isinstance(v,str)]; c=[v for v in q if isinstance(v,(int,float)) and abs(v)>10]
    if n and len(c)>=2: O.append((n[0],c[0],c[1]))
R=json.load(open(sys.argv[1])); S=json.load(open('se.json'))['se']; E={e[0]:e for e in json.load(open('out/dump.json'))['edges']}; nw={}; st={}
D={l.split('|')[0]:l.split('|')[1:] for l in T.split('\n')}; assert len(D)==50 and len({v[0] for v in D.values()})==50
for o in R:
    n,p,d=D[o['g']]; P=np.concatenate([np.array(E[k][15]).reshape(-1,2) for i,_ in o['L'] for k,f in S[i]['ch']]); best=min(((np.hypot(P[:,0]-x,P[:,1]-z).min(),x,z) for m,x,z in O if m==p),default=None)
    if not best: print('Ort fehlt',o['g'],p); continue
    j=np.hypot(P[:,0]-best[1],P[:,1]-best[2]).argmin(); st[o['g']]=[float(P[j][0]),float(P[j][1])]; p=p.replace(' auf dem Eigen','').replace('/Spree',''); p='Görlitz, '+p if p in('Altstadt','Weinhübel','Biesnitz','Königshufen') else p
    nw[o['g']]=[n,('' if best[0]<900 else 'bei ')+p,d]
    if best[0]>700: print(o['g'],p,round(best[0]))
json.dump(nw,open('namenwahl.json','w'),ensure_ascii=False,indent=0); json.dump(st,open('start.json','w')); print(len(nw))
