# Tolvslaget

Svensk nyårsquiz med storskärm, mobilknappar och en egen lokal spelserver. Åtta exempel på logikfrågor ingår.

## Prova själv

Kör `python3 preview.py` och öppna **Tolvslaget.html** i webbläsaren. Filen fungerar utan internet och kan kopieras separat. Den visar samma gränssnitt som spelet. Tryck på **Starta demo**, välj ett svar och tryck på **Lås svaren** följt av **Visa rätt svar**. På datorn växlar **Mobilvy** till smal layout. Fem simulerade spelare deltar. Du styr både frågorna och ditt eget svar.

## Spela tillsammans

1. Anslut telefonerna och värddatorn till samma privata wifi. Använd Python 3.9 eller senare. Inga extra paket behövs.
2. Öppna Terminal i projektmappen och kör `python3 server.py`.
3. Öppna länken märkt **Värd** på datorn. Håll adressen privat. Visa fliken i helskärm på tv:n. Slå på ljud via högtalaren om du vill ha ljudeffekter.
4. Spelarna öppnar adressen som visas på tv:n i sina mobilwebbläsare. Välj ett unikt namn per spelare. Behåll samma webbläsare och flik när du spelar.
5. Starta när alla är med. Varje fråga ger en poäng. Senaste svar som nått servern före tidsgränsen gäller. Om alla svarat kan värden låsa i förtid.
6. Värden visar facit, förklaring och svarsfördelning. Procenten beräknas på inlämnade svar. Poängställningen går att öppna efter varje fråga. Vid lika högsta poäng delas segern.
7. Välj **Spela igen** för ny lobby eller avsluta servern med Ctrl+C. Resultatet sparas bara i minnet.

Länken **Demo** kör ett separat testspel i webbläsaren. Det påverkar aldrig en pågående match.

## Anpassning och tester

- Ändra frågorna i `questions.json` före start. Varje rad innehåller fråga, fyra alternativ, rätt index (0–3) och förklaring. Kör om `python3 preview.py` efter ändringar i exempel eller gränssnitt.
- För kortare rundor kan du köra `SECONDS_PER_ROUND=20 python3 server.py`. Demot använder alltid 30 sekunder.
- Testa spelreglerna med `python3 test_game.py`.

## Nätverk och integritet

Servern använder HTTP på alla nätverksgränssnitt. Använd ett betrott hemnät utan klientisolering. Exponera den inte direkt på internet. Om adressen är fel kan du ange datorns wifi-adress vid start, till exempel `LAN_IP=192.168.1.15 python3 server.py`. Tillåt inkommande anslutningar för Python på hemnätet vid behov.

Exempelfrågor och facit är offentliga i detta repo och ingår i demot. Lägg egna hemliga tävlingsfrågor i en lokal kopia och dela inte demot med dem inlagda.
