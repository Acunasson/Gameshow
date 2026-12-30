# Tolvslaget

En lokal frågesport för nyår. Kräver Python 3.9 eller senare. Inga externa paket.

1. Öppna Terminal i den uppackade mappen och kör `python3 server.py`.
2. Öppna adressen märkt Värd på datorn. Håll adressen privat. Visa fliken i helskärm på tv:n.
3. Anslut telefonerna till samma wifi. Skriv in spelaradressen som visas på tv:n, inklusive http:// och port. Välj ett unikt namn per spelare.
4. Starta när alla är med. Senaste sparade svar gäller efter 30 sekunder. Tryck på Visa rätt svar och sedan Nästa fråga. Ett rätt ger en poäng. Vid lika resultat delas segern.
5. Avsluta med Ctrl+C i Terminal. Alla resultat finns bara i minnet.

Använd ett privat, betrott nätverk utan klientisolering. Servern använder HTTP på alla nätverksgränssnitt och är avsedd för hemmabruk. Publicera den inte på internet. Om spelaradressen visar 127.0.0.1 eller fel nätverk kan du ange datorns wifi-adress vid start, exempelvis `LAN_IP=192.168.1.15 python3 server.py`. Tillåt inkommande anslutningar för Python på hemnätet om det behövs.

Ändra frågorna i questions.json före start. Varje rad innehåller fråga, fyra alternativ, rätt index (0–3) och förklaring. Justera tiden med `SECONDS_PER_ROUND=20 python3 server.py`. Testa med `python3 test_game.py`.
