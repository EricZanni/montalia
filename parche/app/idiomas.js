/* Textos de la app en otros idiomas. Una línea por frase: castellano|català|English|français|italiano|português. {0} es un hueco. */
const IDIOMAS = Object.fromEntries(`
Inicio|Inici|Home|Accueil|Inizio|Início
Vista previa|Vista prèvia|Preview|Aperçu|Anteprima|Pré-visualização
Sube tus vídeos y elige cómo los quieres|Puja els teus vídeos i tria com els vols|Upload your videos and choose how you want them|Ajoute tes vidéos et choisis leur style|Carica i tuoi video e scegli come li vuoi|Envie os seus vídeos e escolha como os quer
Subtítulo. Arrástralo o usa las flechas para moverlo|Subtítol. Arrossega'l o fes servir les fletxes per moure'l|Caption. Drag it or use the arrow keys to move it|Sous-titre. Fais-le glisser ou utilise les flèches pour le déplacer|Sottotitolo. Trascinalo o usa le frecce per spostarlo|Legenda. Arraste-a ou use as setas para a mover
Moderna|Moderna|Modern|Moderne|Moderna|Moderna
Amable|Amable|Friendly|Aimable|Gentile|Amável
Impacto|Impacte|Impact|Impact|Impatto|Impacto
Rotunda|Rotunda|Bold|Affirmée|Decisa|Marcante
De revista|De revista|Magazine|Magazine|Da rivista|De revista
Clásica|Clàssica|Classic|Classique|Classica|Clássica
Digital|Digital|Digital|Numérique|Digitale|Digital
A mano|A mà|Handwritten|À la main|A mano|À mão
De máquina|De màquina|Typewriter|Machine à écrire|Da macchina|De máquina
Potente|Potent|Powerful|Puissante|Potente|Potente
De noticia|De notícia|News|Actualités|Da notiziario|De notícia
Directa|Directa|Direct|Directe|Diretta|Direta
Tecnológica|Tecnològica|Tech|Techno|Tecnologica|Tecnológica
De cómic|De còmic|Comic|BD|Da fumetto|De BD
Globo|Globus|Balloon|Ballon|Palloncino|Balão
Caligrafía|Cal·ligrafia|Calligraphy|Calligraphie|Calligrafia|Caligrafia
Apuntes|Apunts|Notes|Notes|Appunti|Apontamentos
De portada|De portada|Cover|Couverture|Da copertina|De capa
De cine|De cinema|Cinematic|Cinéma|Da cinema|De cinema
Editorial|Editorial|Editorial|Éditoriale|Editoriale|Editorial
No llego al PC. Mira que esté encendido y en la misma wifi.|No arribo al PC. Mira que estigui engegat i a la mateixa wifi.|I can't reach the PC. Check that it's on and on the same Wi-Fi.|Je n'arrive pas à joindre le PC. Vérifie qu'il est allumé et sur le même Wi-Fi.|Non raggiungo il PC. Controlla che sia acceso e sulla stessa rete Wi-Fi.|Não consigo chegar ao PC. Veja se está ligado e na mesma rede Wi-Fi.
Vuelve a abrir la app con el código QR del PC.|Torna a obrir l'app amb el codi QR del PC.|Open the app again with the QR code on the PC.|Rouvre l'app avec le QR code du PC.|Riapri l'app con il codice QR del PC.|Volte a abrir a app com o código QR do PC.
Algo ha fallado.|Alguna cosa ha fallat.|Something went wrong.|Quelque chose a échoué.|Qualcosa è andato storto.|Algo falhou.
Textos|Textos|Text|Textes|Testi|Textos
Subtítulos|Subtítols|Captions|Sous-titres|Sottotitoli|Legendas
Así se van a leer tus subtítulos|Així es llegiran els teus subtítols|This is how your captions will look|Voici comment se liront tes sous-titres|Così si leggeranno i tuoi sottotitoli|É assim que as suas legendas vão aparecer
Sitio|Lloc|Position|Emplacement|Posizione|Posição
Automático|Automàtic|Automatic|Automatique|Automatico|Automático
Abajo, en el centro|A baix, al centre|Bottom center|En bas, au centre|In basso, al centro|Em baixo, ao centro
Abajo, sin tapar la cara|A baix, sense tapar la cara|At the bottom, clear of the face|En bas, sans cacher le visage|In basso, senza coprire il viso|Em baixo, sem tapar o rosto
Donde yo quiera|On jo vulgui|Wherever I want|Où je veux|Dove voglio io|Onde eu quiser
Arrastra el texto en la vista previa|Arrossega el text a la vista prèvia|Drag the text in the preview|Fais glisser le texte dans l'aperçu|Trascina il testo nell'anteprima|Arraste o texto na pré-visualização
Ojo: en esa zona TikTok e Instagram suelen poner sus botones y textos.|Compte: en aquesta zona TikTok i Instagram solen posar els seus botons i textos.|Careful: TikTok and Instagram usually put their buttons and text there.|Attention : TikTok et Instagram placent souvent leurs boutons et textes ici.|Attenzione: in questa zona TikTok e Instagram mettono di solito pulsanti e testi.|Atenção: nessa zona o TikTok e o Instagram costumam pôr botões e textos.
No se ha podido subir.|No s'ha pogut pujar.|Couldn't upload it.|L'envoi a échoué.|Caricamento non riuscito.|Não foi possível enviar.
La subida se ha cortado.|La pujada s'ha tallat.|The upload was interrupted.|L'envoi a été interrompu.|Il caricamento si è interrotto.|O envio foi interrompido.
Añadir otro audio|Afegir un altre àudio|Add another audio file|Ajouter un autre audio|Aggiungi un altro audio|Adicionar outro áudio
Elegir el audio|Triar l'àudio|Choose the audio|Choisir l'audio|Scegli l'audio|Escolher o áudio
Añadir más vídeos|Afegir més vídeos|Add more videos|Ajouter d'autres vidéos|Aggiungi altri video|Adicionar mais vídeos
Elegir vídeos|Triar vídeos|Choose videos|Choisir des vidéos|Scegli i video|Escolher vídeos
También puedes arrastrarlos aquí|També els pots arrossegar aquí|You can also drag them here|Tu peux aussi les glisser ici|Puoi anche trascinarli qui|Também os pode arrastar para aqui
También puedes arrastrarlas aquí|També les pots arrossegar aquí|You can also drag them here|Tu peux aussi les glisser ici|Puoi anche trascinarle qui|Também as pode arrastar para aqui
en espera|en espera|waiting|en attente|in attesa|em espera
escuchando…|escoltant…|listening…|écoute en cours…|ascolto…|a ouvir…
no se ha podido escuchar|no s'ha pogut escoltar|couldn't be transcribed|écoute impossible|ascolto non riuscito|não foi possível ouvir
con voz|amb veu|with speech|avec voix|con voce|com voz
sin voz|sense veu|no speech|sans voix|senza voce|sem voz
Mover {0}. Usa las flechas arriba y abajo|Moure {0}. Fes servir les fletxes amunt i avall|Move {0}. Use the up and down arrow keys|Déplacer {0}. Utilise les flèches haut et bas|Sposta {0}. Usa le frecce su e giù|Mover {0}. Use as setas para cima e para baixo
Audio tal cual|Àudio tal com és|Audio as is|Audio tel quel|Audio così com'è|Áudio tal como está
Sin silencios largos|Sense silencis llargs|No long silences|Sans longs silences|Senza silenzi lunghi|Sem silêncios longos
Se usa entero|S'usa sencer|Used in full|Utilisé en entier|Si usa intero|Usado por inteiro
Recorte automático|Retall automàtic|Auto trim|Coupe automatique|Taglio automatico|Corte automático
Quitar|Treure|Remove|Retirer|Togli|Remover
Quitar {0}|Treure {0}|Remove {0}|Retirer {0}|Togli {0}|Remover {0}
Sale en {0}|Surt a {0}|Appears at {0}|Apparaît à {0}|Appare a {0}|Aparece em {0}
Sale en {0} y {1} veces más|Surt a {0} i {1} vegades més|Appears at {0} and {1} more times|Apparaît à {0} et {1} fois de plus|Appare a {0} e altre {1} volte|Aparece em {0} e mais {1} vezes
Sube el audio para saber cuándo sale|Puja l'àudio per saber quan surt|Upload the audio to see when it appears|Ajoute l'audio pour savoir quand elle apparaît|Carica l'audio per sapere quando appare|Envie o áudio para saber quando aparece
Es la portada|És la portada|It's the cover|C'est la couverture|È la copertina|É a capa
Escribe un nombre|Escriu un nom|Type a name|Écris un nom|Scrivi un nome|Escreva um nome
Escuchando el audio…|Escoltant l'àudio…|Listening to the audio…|Écoute de l'audio…|Ascolto dell'audio…|A ouvir o áudio…
No lo he oído en el audio. Escríbelo como suena o pon el minuto|No ho he sentit a l'àudio. Escriu-ho com sona o posa el minut|I didn't hear it in the audio. Spell it as it sounds or enter the time|Je ne l'ai pas entendu dans l'audio. Écris-le comme il se prononce ou indique la minute|Non l'ho sentito nell'audio. Scrivilo come suona o indica il minuto|Não o ouvi no áudio. Escreva-o como soa ou indique o minuto
Subiendo…|Pujant…|Uploading…|Envoi…|Caricamento…|A enviar…
Añadir más imágenes|Afegir més imatges|Add more images|Ajouter d'autres images|Aggiungi altre immagini|Adicionar mais imagens
Elegir imágenes|Triar imatges|Choose images|Choisir des images|Scegli le immagini|Escolher imagens
¿Qué imágenes salen?|Quines imatges surten?|Which images appear?|Quelles images apparaissent ?|Quali immagini appaiono?|Que imagens aparecem?
Pon a cada una el nombre que se dice en el audio. Saldrá justo cuando suene.|Posa a cada una el nom que es diu a l'àudio. Sortirà just quan soni.|Give each one the name spoken in the audio. It will appear right when it's said.|Donne à chacune le nom prononcé dans l'audio. Elle apparaîtra au moment exact.|Dai a ciascuna il nome che si dice nell'audio. Apparirà proprio quando viene detto.|Dê a cada uma o nome que se diz no áudio. Aparecerá no momento exato.
Sale cuando se diga|Surt quan es digui|Appears when someone says|Apparaît quand on dit|Appare quando si dice|Aparece quando se diz
El libro tal|El llibre tal|That book|Tel livre|Quel libro|O livro tal
Más opciones|Més opcions|More options|Plus d'options|Altre opzioni|Mais opções
O cuando se diga (separa con comas)|O quan es digui (separa amb comes)|Or when someone says (separate with commas)|Ou quand on dit (sépare par des virgules)|O quando si dice (separa con virgole)|Ou quando se diz (separe com vírgulas)
la novela, ese libro|la novel·la, aquell llibre|the novel, that book|le roman, ce livre|il romanzo, quel libro|o romance, esse livro
O en estos minutos exactos|O en aquests minuts exactes|Or at these exact times|Ou à ces minutes précises|O in questi minuti esatti|Ou nestes minutos exatos
Usar de portada|Fer servir de portada|Use as cover|Utiliser comme couverture|Usa come copertina|Usar como capa
Se ve cuando no toca ninguna otra|Es veu quan no en toca cap altra|Shown when no other image is due|Affichée quand aucune autre n'est prévue|Si vede quando non ce n'è un'altra|Aparece quando não há outra
Quitar imagen|Treure la imatge|Remove image|Retirer l'image|Togli immagine|Remover imagem
¿Cuánto se queda cada imagen?|Quanta estona es queda cada imatge?|How long does each image stay?|Combien de temps reste chaque image ?|Quanto resta ogni immagine?|Quanto tempo fica cada imagem?
Poco|Poc|Short|Peu|Poco|Pouco
4 segundos|4 segons|4 seconds|4 secondes|4 secondi|4 segundos
8 segundos|8 segons|8 seconds|8 secondes|8 secondi|8 segundos
Un rato|Una estona|A while|Un moment|Un po'|Um pouco
Hasta la siguiente|Fins a la següent|Until the next one|Jusqu'à la suivante|Fino alla successiva|Até à seguinte
¿Cómo se ven?|Com es veuen?|How do they look?|Comment s'affichent-elles ?|Come si vedono?|Como se veem?
Enteras|Senceres|Whole|Entières|Intere|Inteiras
Sobre un fondo desenfocado|Sobre un fons desenfocat|On a blurred background|Sur un fond flou|Su uno sfondo sfocato|Sobre um fundo desfocado
A toda pantalla|A pantalla completa|Full screen|Plein écran|A tutto schermo|Ecrã inteiro
Se recortan los bordes|Es retallen les vores|The edges are cropped|Les bords sont coupés|I bordi vengono tagliati|As margens são cortadas
Movimiento|Moviment|Motion|Mouvement|Movimento|Movimento
Quietas|Quietes|Still|Fixes|Ferme|Paradas
Zoom suave|Zoom suau|Gentle zoom|Zoom doux|Zoom morbido|Zoom suave
Zoom vivo|Zoom viu|Lively zoom|Zoom vif|Zoom vivace|Zoom vivo
Volumen de la música|Volum de la música|Music volume|Volume de la musique|Volume della musica|Volume da música
Bajito|Baixet|Low|Bas|Basso|Baixo
Normal|Normal|Normal|Normal|Normale|Normal
Alto|Alt|High|Fort|Alto|Alto
Usando otra canción|Fent servir una altra cançó|Using another song|Autre chanson utilisée|In uso un'altra canzone|A usar outra música
Cambiar la canción|Canviar la cançó|Change the song|Changer la chanson|Cambia la canzone|Mudar a música
Subir otra canción|Pujar una altra cançó|Upload another song|Ajouter une autre chanson|Carica un'altra canzone|Enviar outra música
Comprueba que tienes permiso para usarla|Comprova que tens permís per fer-la servir|Make sure you have permission to use it|Vérifie que tu as le droit de l'utiliser|Verifica di avere il permesso di usarla|Verifique se tem autorização para a usar
¿En qué idioma se habla?|En quin idioma es parla?|What language is spoken?|Quelle langue est parlée ?|In che lingua si parla?|Que língua se fala?
Al cambiar el idioma se vuelve a escuchar todo y se pierden las frases que has corregido. ¿Seguir?|En canviar l'idioma es torna a escoltar tot i es perden les frases que has corregit. Vols seguir?|Changing the language transcribes everything again and you lose the sentences you corrected. Continue?|Changer la langue relance toute l'écoute et efface les phrases corrigées. Continuer ?|Cambiando lingua si riascolta tutto e si perdono le frasi corrette. Continuare?|Ao mudar a língua volta-se a ouvir tudo e perdem-se as frases corrigidas. Continuar?
Los subtítulos salen en ese mismo idioma.|Els subtítols surten en aquest mateix idioma.|Captions come out in that same language.|Les sous-titres sont dans cette même langue.|I sottotitoli escono nella stessa lingua.|As legendas saem nessa mesma língua.
Vídeos|Vídeos|Videos|Vidéos|Video|Vídeos
Formato|Format|Format|Format|Formato|Formato
Ritmo|Ritme|Pace|Rythme|Ritmo|Ritmo
Letra|Lletra|Font|Police|Carattere|Letra
Animación|Animació|Animation|Animation|Animazione|Animação
Color|Color|Color|Couleur|Colore|Cor
Color {0}|Color {0}|Color {0}|Couleur {0}|Colore {0}|Cor {0}
Música|Música|Music|Musique|Musica|Música
Efectos|Efectes|Effects|Effets|Effetti|Efeitos
Audio|Àudio|Audio|Audio|Audio|Áudio
Imágenes|Imatges|Images|Images|Immagini|Imagens
¿Qué audio usamos?|Quin àudio fem servir?|Which audio do we use?|Quel audio utilise-t-on ?|Quale audio usiamo?|Que áudio usamos?
Vale MP3, WAV o M4A. Si subes varios, se unen en este orden.|Val MP3, WAV o M4A. Si en puges uns quants, s'uneixen en aquest ordre.|MP3, WAV or M4A. If you upload several, they're joined in this order.|MP3, WAV ou M4A. S'il y en a plusieurs, ils sont assemblés dans cet ordre.|Vanno bene MP3, WAV o M4A. Se ne carichi più di uno, si uniscono in quest'ordine.|MP3, WAV ou M4A. Se enviar vários, juntam-se por esta ordem.
¿Qué vídeos montamos?|Quins vídeos muntem?|Which videos do we edit?|Quelles vidéos monte-t-on ?|Quali video montiamo?|Que vídeos montamos?
Arrastra las rayas para cambiar el orden.|Arrossega les ratlles per canviar l'ordre.|Drag the lines to change the order.|Fais glisser les lignes pour changer l'ordre.|Trascina le righe per cambiare l'ordine.|Arraste as linhas para mudar a ordem.
Se guardan en tu PC. Los originales no se tocan.|Es guarden al teu PC. Els originals no es toquen.|They're saved on your PC. Your originals aren't touched.|Elles restent sur ton PC. Les originaux ne sont pas modifiés.|Si salvano sul tuo PC. Gli originali non si toccano.|Ficam guardados no seu PC. Os originais não são alterados.
¿Dónde lo vas a subir?|On el pujaràs?|Where will you post it?|Où vas-tu la publier ?|Dove lo pubblicherai?|Onde o vai publicar?
Forma|Forma|Shape|Forme|Forma|Forma
Vertical|Vertical|Vertical|Verticale|Verticale|Vertical
Horizontal|Horitzontal|Horizontal|Horizontale|Orizzontale|Horizontal
Reels, TikTok, Shorts|Reels, TikTok, Shorts|Reels, TikTok, Shorts|Reels, TikTok, Shorts|Reels, TikTok, Shorts|Reels, TikTok, Shorts
YouTube, web|YouTube, web|YouTube, web|YouTube, web|YouTube, web|YouTube, web
Hay vídeos con otra forma. ¿Qué hago?|Hi ha vídeos amb una altra forma. Què faig?|Some videos have a different shape. What should I do?|Certaines vidéos ont une autre forme. Que faire ?|Ci sono video di forma diversa. Che faccio?|Há vídeos com outra forma. O que faço?
Que se vean enteros|Que es vegin sencers|Show them whole|Les afficher en entier|Mostrarli interi|Mostrá-los inteiros
Con el fondo desenfocado|Amb el fons desenfocat|With a blurred background|Avec un fond flou|Con lo sfondo sfocato|Com o fundo desfocado
Que llenen la pantalla|Que omplin la pantalla|Fill the screen|Remplir l'écran|Riempire lo schermo|Encher o ecrã
Se recortan los lados|Es retallen els costats|The sides are cropped|Les côtés sont coupés|I lati vengono tagliati|Os lados são cortados
¿Qué ritmo quieres?|Quin ritme vols?|What pace do you want?|Quel rythme veux-tu ?|Che ritmo vuoi?|Que ritmo quer?
Cortes|Talls|Cuts|Coupes|Tagli|Cortes
Tranquilo|Tranquil|Relaxed|Tranquille|Tranquillo|Tranquilo
Deja respirar las pausas|Deixa respirar les pauses|Lets the pauses breathe|Laisse respirer les pauses|Lascia respirare le pause|Deixa respirar as pausas
Natural|Natural|Natural|Naturel|Naturale|Natural
Quita los silencios largos|Treu els silencis llargs|Removes long silences|Retire les longs silences|Toglie i silenzi lunghi|Remove os silêncios longos
Rápido|Ràpid|Fast|Rapide|Veloce|Rápido
Sin huecos, directo|Sense buits, directe|No gaps, straight to it|Sans temps mort, direct|Senza vuoti, diretto|Sem falhas, direto
Movimiento de cámara|Moviment de càmera|Camera movement|Mouvement de caméra|Movimento di camera|Movimento de câmara
Quieta|Quieta|Still|Fixe|Ferma|Parada
Zooms suaves|Zooms suaus|Gentle zooms|Zooms doux|Zoom morbidi|Zooms suaves
Zooms vivos|Zooms vius|Lively zooms|Zooms vifs|Zoom vivaci|Zooms vivos
¿Cómo quieres los subtítulos?|Com vols els subtítols?|How do you want the captions?|Comment veux-tu les sous-titres ?|Come vuoi i sottotitoli?|Como quer as legendas?
Poner subtítulos|Posar subtítols|Add captions|Mettre des sous-titres|Metti i sottotitoli|Pôr legendas
Con lo que se dice en el audio|Amb el que es diu a l'àudio|From what's said in the audio|Avec ce qui est dit dans l'audio|Con ciò che si dice nell'audio|Com o que se diz no áudio
Con lo que dices en el vídeo|Amb el que dius al vídeo|From what you say in the video|Avec ce que tu dis dans la vidéo|Con ciò che dici nel video|Com o que diz no vídeo
Estilo|Estil|Style|Style|Stile|Estilo
Grandes|Grans|Big|Grands|Grandi|Grandes
Dos palabras a la vez|Dues paraules alhora|Two words at a time|Deux mots à la fois|Due parole alla volta|Duas palavras de cada vez
Limpios|Nets|Clean|Épurés|Puliti|Limpas
Una frase corta|Una frase curta|One short sentence|Une phrase courte|Una frase breve|Uma frase curta
En una caja|En una caixa|In a box|Dans un cadre|In un riquadro|Numa caixa
Sobre fondo oscuro|Sobre fons fosc|On a dark background|Sur fond sombre|Su sfondo scuro|Sobre fundo escuro
Palabra a palabra|Paraula a paraula|Word by word|Mot à mot|Parola per parola|Palavra a palavra
Muy grandes|Molt grans|Very big|Très grands|Molto grandi|Muito grandes
Detalles|Detalls|Details|Détails|Dettagli|Detalhes
Destacar palabras importantes|Destacar paraules importants|Highlight important words|Mettre en valeur les mots importants|Evidenzia le parole importanti|Destacar palavras importantes
Todo en mayúsculas|Tot en majúscules|All caps|Tout en majuscules|Tutto maiuscolo|Tudo em maiúsculas
¿Qué letra te va?|Quina lletra t'agrada?|Which font suits you?|Quelle police te plaît ?|Che carattere ti piace?|Que letra prefere?
¿Cómo se mueve todo?|Com es mou tot?|How does it all move?|Comment tout s'anime ?|Come si muove tutto?|Como se move tudo?
Los textos|Els textos|Text|Les textes|I testi|Os textos
Suave|Suau|Soft|Doux|Morbido|Suave
Suben y se posan|Pugen i es posen|Rise and settle|Montent et se posent|Salgono e si posano|Sobem e pousam
Rebote|Rebot|Bounce|Rebond|Rimbalzo|Ressalto
Crecen con un pequeño bote|Creixen amb un petit bot|Grow with a small bounce|Grandissent avec un petit rebond|Crescono con un piccolo rimbalzo|Crescem com um pequeno salto
Enfoque|Enfocament|Focus|Mise au point|Messa a fuoco|Foco
De borroso a nítido|De borrós a nítid|From blurry to sharp|Du flou au net|Da sfocato a nitido|De desfocado a nítido
Persiana|Persiana|Blinds|Store|Tapparella|Persiana
Salen desde abajo|Surten des de baix|Come up from below|Arrivent par le bas|Escono dal basso|Saem de baixo
Letra a letra|Lletra a lletra|Letter by letter|Lettre par lettre|Lettera per lettera|Letra a letra
Como si se escribieran|Com si s'escrivissin|As if being typed|Comme si on les tapait|Come se si scrivessero|Como se fossem escritas
Rotulador|Retolador|Marker|Surligneur|Evidenziatore|Marcador
Marca las palabras importantes|Marca les paraules importants|Marks the important words|Surligne les mots importants|Segna le parole importanti|Marca as palavras importantes
Sin animación|Sense animació|No animation|Sans animation|Senza animazione|Sem animação
Aparecen de golpe|Apareixen de cop|Appear at once|Apparaissent d'un coup|Appaiono di colpo|Aparecem de repente
Para que se note, activa «Destacar palabras importantes» en Subtítulos.|Perquè es noti, activa «Destacar paraules importants» a Subtítols.|To see it, turn on “Highlight important words” in Captions.|Pour que ça se voie, active « Mettre en valeur les mots importants » dans Sous-titres.|Perché si noti, attiva «Evidenzia le parole importanti» in Sottotitoli.|Para se notar, ative «Destacar palavras importantes» em Legendas.
De una imagen a otra|D'una imatge a una altra|From one image to the next|D'une image à l'autre|Da un'immagine all'altra|De uma imagem para outra
De un vídeo a otro|D'un vídeo a un altre|From one video to the next|D'une vidéo à l'autre|Da un video all'altro|De um vídeo para outro
Corte|Tall|Cut|Coupe|Taglio|Corte
Directo|Directe|Straight|Directe|Diretto|Direto
Fundido|Fosa|Fade|Fondu|Dissolvenza|Fusão
Una se vuelve la otra|L'una es torna l'altra|One becomes the other|L'une devient l'autre|Una diventa l'altra|Uma transforma-se na outra
Desliza|Llisca|Slide|Glissement|Scorrimento|Deslizar
Una empuja a la otra|L'una empeny l'altra|One pushes the other|L'une pousse l'autre|Una spinge l'altra|Uma empurra a outra
Cortina|Cortina|Wipe|Rideau|Tendina|Cortina
Se descubre de lado|Es descobreix de costat|Revealed from the side|Se dévoile de côté|Si scopre di lato|Revela-se de lado
Acerca|Apropa|Zoom in|Rapproche|Avvicina|Aproximar
Entra con un zoom|Entra amb un zoom|Enters with a zoom|Arrive avec un zoom|Entra con uno zoom|Entra com um zoom
Solo se nota si hay dos imágenes o más.|Només es nota si hi ha dues imatges o més.|Only noticeable with two or more images.|Visible seulement avec deux images ou plus.|Si nota solo con due o più immagini.|Só se nota com duas ou mais imagens.
Solo se nota si subes dos vídeos o más.|Només es nota si puges dos vídeos o més.|Only noticeable with two or more videos.|Visible seulement avec deux vidéos ou plus.|Si nota solo con due o più video.|Só se nota com dois ou mais vídeos.
¿Qué colores usamos?|Quins colors fem servir?|Which colors do we use?|Quelles couleurs utilise-t-on ?|Che colori usiamo?|Que cores usamos?
Tu color|El teu color|Your color|Ta couleur|Il tuo colore|A sua cor
Otro color|Un altre color|Another color|Autre couleur|Altro colore|Outra cor
Es el fondo cuando no sale ninguna imagen, y el de las palabras destacadas.|És el fons quan no surt cap imatge, i el de les paraules destacades.|It's the background when no image is showing, and the color of highlighted words.|C'est le fond quand il n'y a pas d'image, et la couleur des mots mis en valeur.|È lo sfondo quando non c'è un'immagine, e il colore delle parole evidenziate.|É o fundo quando não há imagem, e a cor das palavras destacadas.
Aspecto de la imagen|Aspecte de la imatge|Look of the picture|Aspect de l'image|Aspetto dell'immagine|Aspeto da imagem
Colores vivos|Colors vius|Vivid colors|Couleurs vives|Colori vivaci|Cores vivas
Cálida|Càlida|Warm|Chaude|Calda|Quente
Fría|Freda|Cool|Froide|Fredda|Fria
Blanco y negro|Blanc i negre|Black and white|Noir et blanc|Bianco e nero|Preto e branco
¿Qué música ponemos?|Quina música posem?|What music do we add?|Quelle musique met-on ?|Che musica mettiamo?|Que música pomos?
¿Cuántos efectos de sonido?|Quants efectes de so?|How many sound effects?|Combien d'effets sonores ?|Quanti effetti sonori?|Quantos efeitos sonoros?
Un soplo suave cada vez que cambia la imagen.|Un buf suau cada cop que canvia la imatge.|A soft whoosh each time the image changes.|Un souffle léger à chaque changement d'image.|Un soffio leggero a ogni cambio d'immagine.|Um sopro suave sempre que a imagem muda.
Golpes, clics y pasos entre escenas.|Cops, clics i passos entre escenes.|Hits, clicks and scene changes.|Coups, clics et passages entre scènes.|Colpi, clic e passaggi tra scene.|Batidas, cliques e passagens entre cenas.
Ninguno|Cap|None|Aucun|Nessuno|Nenhum
Pocos|Pocs|Few|Peu|Pochi|Poucos
Solo los importantes|Només els importants|Only the important ones|Seulement les importants|Solo quelli importanti|Só os importantes
Muchos|Molts|Many|Beaucoup|Molti|Muitos
Más fuertes|Més forts|Louder|Plus forts|Più forti|Mais fortes
¿Algún texto en pantalla?|Algun text en pantalla?|Any on-screen text?|Un texte à l'écran ?|Qualche testo sullo schermo?|Algum texto no ecrã?
Los dos son opcionales.|Tots dos són opcionals.|Both are optional.|Les deux sont facultatifs.|Sono entrambi facoltativi.|Ambos são opcionais.
Título del podcast|Títol del pòdcast|Podcast title|Titre du podcast|Titolo del podcast|Título do podcast
Libros que hay que leer|Llibres que cal llegir|Books you should read|Livres à lire absolument|Libri da leggere|Livros a ler
Título al empezar|Títol en començar|Opening title|Titre au début|Titolo all'inizio|Título ao começar
3 trucos para grabar mejor|3 trucs per gravar millor|3 tricks to film better|3 astuces pour mieux filmer|3 trucchi per riprendere meglio|3 truques para filmar melhor
Mensaje al acabar|Missatge en acabar|Closing message|Message de fin|Messaggio finale|Mensagem final
Sígueme para más|Segueix-me per a més|Follow me for more|Suis-moi pour plus|Seguimi per altro|Siga-me para mais
Preguntas|Preguntes|Questions|Questions|Domande|Perguntas
Atrás|Enrere|Back|Retour|Indietro|Voltar
Montar|Muntar|Edit|Monter|Monta|Montar
Montar mi podcast|Muntar el meu pòdcast|Make my podcast|Monter mon podcast|Monta il mio podcast|Montar o meu podcast
Montar mi vídeo|Muntar el meu vídeo|Make my video|Monter ma vidéo|Monta il mio video|Montar o meu vídeo
Siguiente|Següent|Next|Suivant|Avanti|Seguinte
Montando tu podcast|Muntant el teu pòdcast|Making your podcast|Montage de ton podcast|Montaggio del tuo podcast|A montar o seu podcast
Montando tu vídeo|Muntant el teu vídeo|Making your video|Montage de ta vidéo|Montaggio del tuo video|A montar o seu vídeo
Puedes cerrar la app del móvil. El PC sigue trabajando, no lo apagues.|Pots tancar l'app del mòbil. El PC segueix treballant, no l'apaguis.|You can close the app on your phone. The PC keeps working, so don't turn it off.|Tu peux fermer l'app sur ton téléphone. Le PC continue, ne l'éteins pas.|Puoi chiudere l'app sul telefono. Il PC continua a lavorare, non spegnerlo.|Pode fechar a app no telemóvel. O PC continua a trabalhar, não o desligue.
Parar|Aturar|Stop|Arrêter|Ferma|Parar
Parar {0}|Aturar {0}|Stop {0}|Arrêter {0}|Ferma {0}|Parar {0}
Pulsa «Volver a montar» para ver los cambios.|Prem «Tornar a muntar» per veure els canvis.|Press “Make it again” to see the changes.|Appuie sur « Refaire le montage » pour voir les changements.|Premi «Rimonta» per vedere le modifiche.|Prima «Voltar a montar» para ver as alterações.
Ya está tu vídeo|Ja tens el vídeo|Your video is ready|Ta vidéo est prête|Il tuo video è pronto|O seu vídeo está pronto
Míralo entero antes de publicarlo.|Mira'l sencer abans de publicar-lo.|Watch it all the way through before posting.|Regarde-la en entier avant de la publier.|Guardalo tutto prima di pubblicarlo.|Veja-o até ao fim antes de publicar.
¿Cambiamos algo?|Canviem alguna cosa?|Change anything?|On change quelque chose ?|Cambiamo qualcosa?|Mudamos alguma coisa?
Pega esto en la descripción|Enganxa això a la descripció|Paste this in the description|Colle ceci dans la description|Incolla questo nella descrizione|Cole isto na descrição
Dónde puedes usarla:|On la pots fer servir:|Where you can use it:|Où tu peux l'utiliser :|Dove puoi usarla:|Onde a pode usar:
cualquier sitio, citando al autor|a tot arreu, citant l'autor|anywhere, crediting the artist|partout, en citant l'auteur|ovunque, citando l'autore|em qualquer lado, citando o autor
solo YouTube|només YouTube|YouTube only|YouTube uniquement|solo YouTube|só no YouTube
tus videos en redes, citando la canción; para cine, juegos o tele hay que pedir permiso|els teus vídeos a xarxes, citant la cançó; per a cinema, jocs o tele cal demanar permís|your social videos, crediting the song; film, games or TV need permission|tes vidéos sur les réseaux, en citant la chanson ; pour le cinéma, les jeux ou la télé, il faut une autorisation|i tuoi video sui social, citando la canzone; per cinema, giochi o TV serve il permesso|os seus vídeos nas redes, citando a música; para cinema, jogos ou TV é preciso autorização
Copiado.|Copiat.|Copied.|Copié.|Copiato.|Copiado.
Copiar|Copiar|Copy|Copier|Copia|Copiar
Lo que se dice|El que es diu|What is said|Ce qui est dit|Ciò che si dice|O que se diz
Lo que dices|El que dius|What you say|Ce que tu dis|Ciò che dici|O que diz
Corrige una palabra mal escrita o quita la frase que sobre.|Corregeix una paraula mal escrita o treu la frase que sobri.|Fix a misspelled word or remove a sentence you don't need.|Corrige un mot mal écrit ou retire une phrase en trop.|Correggi una parola sbagliata o togli la frase di troppo.|Corrija uma palavra mal escrita ou remova a frase a mais.
Frase|Frase|Sentence|Phrase|Frase|Frase
Poner|Posar|Add back|Remettre|Rimetti|Repor
Descargar|Baixar|Download|Télécharger|Scarica|Transferir
Volver a montar|Tornar a muntar|Make it again|Refaire le montage|Rimonta|Voltar a montar
El montaje se ha parado.|El muntatge s'ha aturat.|Editing has stopped.|Le montage s'est arrêté.|Il montaggio si è fermato.|A montagem parou.
Sin montar|Sense muntar|Not made yet|Pas encore montée|Da montare|Por montar
Montando…|Muntant…|Working…|Montage…|Montaggio…|A montar…
Listo|A punt|Ready|Prête|Pronto|Pronto
Sin terminar|Sense acabar|Unfinished|Inachevée|Non finito|Por terminar
¿Qué montamos hoy?|Què muntem avui?|What are we making today?|On monte quoi aujourd'hui ?|Cosa montiamo oggi?|O que montamos hoje?
Estudio|Estudi|Studio|Studio|Studio|Estúdio
Un vídeo hablado, montado solo: cortes, efectos, sonido y textos|Un vídeo parlat, muntat sol: talls, efectes, so i textos|A talking video that edits itself: cuts, effects, sound and text|Une vidéo parlée, montée toute seule : coupes, effets, son et textes|Un video parlato che si monta da solo: tagli, effetti, suono e testi|Um vídeo falado, montado sozinho: cortes, efeitos, som e textos
Vídeo con preguntas|Vídeo amb preguntes|Video with questions|Vidéo avec questions|Video con domande|Vídeo com perguntas
Unes varios clips y eliges cada cosa|Uneixes uns quants clips i tries cada cosa|Join several clips and choose every detail|Assemble plusieurs clips et choisis chaque détail|Unisci più clip e scegli ogni cosa|Junta vários clipes e escolhe cada coisa
Podcast|Pòdcast|Podcast|Podcast|Podcast|Podcast
Un audio, con imágenes que salen cuando se nombran|Un àudio, amb imatges que surten quan s'anomenen|An audio track with images that appear when mentioned|Un audio, avec des images qui apparaissent quand on les nomme|Un audio, con immagini che appaiono quando si nominano|Um áudio, com imagens que aparecem quando são ditas
Tus vídeos|Els teus vídeos|Your videos|Tes vidéos|I tuoi video|Os seus vídeos
vídeo|vídeo|video|vidéo|video|vídeo
Abrir {0}|Obrir {0}|Open {0}|Ouvrir {0}|Apri {0}|Abrir {0}
Borrar|Esborrar|Delete|Supprimer|Elimina|Apagar
Borrar {0}|Esborrar {0}|Delete {0}|Supprimer {0}|Elimina {0}|Apagar {0}
¿Borrar este proyecto y su vídeo montado? No se puede deshacer. Tus vídeos originales no se tocan.|Vols esborrar aquest projecte i el vídeo muntat? No es pot desfer. Els teus vídeos originals no es toquen.|Delete this project and its finished video? This can't be undone. Your original videos aren't touched.|Supprimer ce projet et sa vidéo montée ? C'est irréversible. Tes vidéos originales ne sont pas touchées.|Eliminare questo progetto e il video montato? Non si può annullare. I video originali non si toccano.|Apagar este projeto e o vídeo montado? Não se pode anular. Os seus vídeos originais não são alterados.
Subes los vídeos, los ordenas, respondes unas preguntas y tu PC lo monta.|Puges els vídeos, els ordenes, respons unes preguntes i el teu PC ho munta.|Upload your videos, put them in order, answer a few questions and your PC does the edit.|Tu ajoutes les vidéos, tu les ordonnes, tu réponds à quelques questions et ton PC fait le montage.|Carichi i video, li ordini, rispondi a qualche domanda e il tuo PC li monta.|Envia os vídeos, ordena-os, responde a umas perguntas e o seu PC monta-os.
Código QR para abrir la app en el móvil|Codi QR per obrir l'app al mòbil|QR code to open the app on your phone|QR code pour ouvrir l'app sur le téléphone|Codice QR per aprire l'app sul telefono|Código QR para abrir a app no telemóvel
Úsala en el móvil|Fes-la servir al mòbil|Use it on your phone|Utilise-la sur ton téléphone|Usala sul telefono|Use-a no telemóvel
Con la misma wifi, escanea este código. Luego, en el menú del navegador, elige «Añadir a pantalla de inicio». No lo compartas: quien lo tenga puede entrar.|Amb la mateixa wifi, escaneja aquest codi. Després, al menú del navegador, tria «Afegir a la pantalla d'inici». No el comparteixis: qui el tingui pot entrar.|On the same Wi-Fi, scan this code. Then choose “Add to home screen” in the browser menu. Don't share it: anyone who has it can get in.|Sur le même Wi-Fi, scanne ce code. Puis, dans le menu du navigateur, choisis « Ajouter à l'écran d'accueil ». Ne le partage pas : qui l'a peut entrer.|Con la stessa Wi-Fi, scansiona questo codice. Poi, nel menu del browser, scegli «Aggiungi a schermata Home». Non condividerlo: chi ce l'ha può entrare.|Na mesma rede Wi-Fi, leia este código. Depois, no menu do navegador, escolha «Adicionar ao ecrã principal». Não o partilhe: quem o tiver pode entrar.
No llego al PC. Mira que la app siga abierta.|No arribo al PC. Mira que l'app segueixi oberta.|I can't reach the PC. Check that the app is still open.|Je n'arrive pas à joindre le PC. Vérifie que l'app est toujours ouverte.|Non raggiungo il PC. Controlla che l'app sia ancora aperta.|Não consigo chegar ao PC. Veja se a app continua aberta.
Vuelve a abrir la app.|Torna a obrir l'app.|Open the app again.|Rouvre l'app.|Riapri l'app.|Volte a abrir a app.
No he podido subirlo.|No l'he pogut pujar.|I couldn't upload it.|Je n'ai pas pu l'envoyer.|Non sono riuscito a caricarlo.|Não consegui enviá-lo.
Elige un vídeo tuyo hablando|Tria un vídeo teu parlant|Choose a video of you talking|Choisis une vidéo où tu parles|Scegli un video in cui parli|Escolha um vídeo seu a falar
O arrástralo aquí. Mejor en vertical, con la cara visible.|O arrossega'l aquí. Millor en vertical, amb la cara visible.|Or drag it here. Best in vertical, with your face visible.|Ou glisse-la ici. De préférence verticale, visage visible.|O trascinalo qui. Meglio in verticale, con il viso visibile.|Ou arraste-o para aqui. De preferência vertical, com o rosto visível.
Trabajando…|Treballant…|Working…|En cours…|In corso…|A trabalhar…
Sube el vídeo en bruto y sale montado|Puja el vídeo en brut i surt muntat|Upload raw footage, get a finished edit|Ajoute la vidéo brute, elle ressort montée|Carica il video grezzo ed esce montato|Envie o vídeo em bruto e sai montado
Quita silencios y titubeos, mueve la cámara y pone textos, transiciones, efectos y música. Luego cambias lo que quieras.|Treu silencis i dubtes, mou la càmera i posa textos, transicions, efectes i música. Després canvies el que vulguis.|It removes silences and stumbles, moves the camera and adds text, transitions, effects and music. Then you change whatever you like.|Il retire silences et hésitations, bouge la caméra et ajoute textes, transitions, effets et musique. Ensuite, tu changes ce que tu veux.|Toglie silenzi ed esitazioni, muove la camera e mette testi, transizioni, effetti e musica. Poi cambi quello che vuoi.|Remove silêncios e hesitações, move a câmara e põe textos, transições, efeitos e música. Depois muda o que quiser.
Estudio solo está instalado en el ordenador donde se creó. Aquí puedes usar los otros dos modos de la app.|Estudi només està instal·lat a l'ordinador on es va crear. Aquí pots fer servir els altres dos modes de l'app.|Studio is only installed on the computer where it was created. Here you can use the app's other two modes.|Studio n'est installé que sur l'ordinateur où il a été créé. Ici, tu peux utiliser les deux autres modes.|Studio è installato solo sul computer dove è stato creato. Qui puoi usare le altre due modalità.|O Estúdio só está instalado no computador onde foi criado. Aqui pode usar os outros dois modos da app.
¿Borrar «{0}» y su montaje? No se puede deshacer. Tu vídeo original no se toca.|Vols esborrar «{0}» i el seu muntatge? No es pot desfer. El teu vídeo original no es toca.|Delete “{0}” and its edit? This can't be undone. Your original video isn't touched.|Supprimer « {0} » et son montage ? C'est irréversible. Ta vidéo originale n'est pas touchée.|Eliminare «{0}» e il suo montaggio? Non si può annullare. Il video originale non si tocca.|Apagar «{0}» e a sua montagem? Não se pode anular. O vídeo original não é alterado.
Mis vídeos|Els meus vídeos|My videos|Mes vidéos|I miei video|Os meus vídeos
¿Cómo lo quieres?|Com el vols?|How do you want it?|Comment la veux-tu ?|Come lo vuoi?|Como o quer?
¿En qué idioma hablas?|En quin idioma parles?|What language do you speak in it?|Quelle langue parles-tu ?|In che lingua parli?|Em que língua fala?
Para los fondos, los gráficos y la palabra grande.|Per als fons, els gràfics i la paraula gran.|For backgrounds, graphics and the big word.|Pour les fonds, les graphismes et le grand mot.|Per gli sfondi, la grafica e la parola grande.|Para os fundos, os gráficos e a palavra grande.
Palabra grande|Paraula gran|Big word|Grand mot|Parola grande|Palavra grande
Como tu color|Com el teu color|Same as your color|Comme ta couleur|Come il tuo colore|Como a sua cor
Palabras pequeñas|Paraules petites|Small words|Petits mots|Parole piccole|Palavras pequenas
Qué le pongo|Què hi poso|What to add|Ce que j'ajoute|Cosa ci metto|O que lhe ponho
Lo que dices, con las palabras clave en grande|El que dius, amb les paraules clau en gran|What you say, with key words in large type|Ce que tu dis, avec les mots clés en grand|Ciò che dici, con le parole chiave in grande|O que diz, com as palavras-chave em grande
Transiciones|Transicions|Transitions|Transitions|Transizioni|Transições
Una por cambio de tema, como mucho cada 10 segundos|Una per canvi de tema, com a molt cada 10 segons|One per change of topic, at most every 10 seconds|Une par changement de sujet, au plus toutes les 10 secondes|Una per cambio di argomento, al massimo ogni 10 secondi|Uma por mudança de tema, no máximo a cada 10 segundos
Efectos de sonido y golpes|Efectes de so i cops|Sound effects and hits|Effets sonores et impacts|Effetti sonori e colpi|Efeitos sonoros e batidas
Clavados a tus gestos|Clavats als teus gestos|Locked to your gestures|Calés sur tes gestes|Agganciati ai tuoi gesti|Sincronizados com os seus gestos
Cierre en negro|Tancament en negre|Close to black|Fermeture au noir|Chiusura in nero|Fecho a preto
Quítalo si quieres que se repita en bucle|Treu-lo si vols que es repeteixi en bucle|Turn it off if you want the video to loop|Retire-la si tu veux une lecture en boucle|Toglila se vuoi che si ripeta in loop|Desligue se quiser que se repita em ciclo
Pantalla final|Pantalla final|End screen|Écran de fin|Schermata finale|Ecrã final
Opcional. Déjala vacía si no la quieres.|Opcional. Deixa-la buida si no la vols.|Optional. Leave it blank if you don't want one.|Facultatif. Laisse vide si tu n'en veux pas.|Facoltativa. Lasciala vuota se non la vuoi.|Opcional. Deixe vazio se não o quiser.
Texto pequeño|Text petit|Small text|Petit texte|Testo piccolo|Texto pequeno
así es como creé|així és com vaig crear|this is how I made|voici comment j'ai créé|ecco come ho creato|foi assim que criei
Botón|Botó|Button|Bouton|Pulsante|Botão
A la pantalla final le falta la palabra grande o el botón.|A la pantalla final li falta la paraula gran o el botó.|The end screen is missing the big word or the button.|Il manque le grand mot ou le bouton à l'écran de fin.|Alla schermata finale manca la parola grande o il pulsante.|Falta ao ecrã final a palavra grande ou o botão.
Se hace un montaje nuevo y se pierden los cambios que hayas hecho a mano. ¿Seguir?|Es fa un muntatge nou i es perden els canvis que hagis fet a mà. Vols seguir?|This makes a new edit and you lose any changes made by hand. Continue?|Un nouveau montage est créé et tes changements manuels sont perdus. Continuer ?|Si fa un nuovo montaggio e si perdono le modifiche fatte a mano. Continuare?|Faz-se uma montagem nova e perdem-se as alterações feitas à mão. Continuar?
Montar de nuevo|Muntar de nou|Make it again|Refaire le montage|Rimonta|Montar de novo
Volver|Tornar|Back|Retour|Indietro|Voltar
El vídeo ya está analizado: solo tarda en montarse.|El vídeo ja està analitzat: només triga a muntar-se.|The video has already been analyzed: it only needs to be edited.|La vidéo est déjà analysée : il ne reste que le montage.|Il video è già analizzato: resta solo il montaggio.|O vídeo já está analisado: só falta montá-lo.
La primera vez tarda unos {0} minutos. No apagues el PC.|La primera vegada triga uns {0} minuts. No apaguis el PC.|The first time takes about {0} minutes. Don't turn off the PC.|La première fois prend environ {0} minutes. N'éteins pas le PC.|La prima volta ci vogliono circa {0} minuti. Non spegnere il PC.|Da primeira vez demora cerca de {0} minutos. Não desligue o PC.
Puedes cerrar esta pestaña. El PC sigue trabajando mientras la app esté abierta.|Pots tancar aquesta pestanya. El PC segueix treballant mentre l'app estigui oberta.|You can close this tab. The PC keeps working while the app is open.|Tu peux fermer cet onglet. Le PC continue tant que l'app est ouverte.|Puoi chiudere questa scheda. Il PC continua finché l'app è aperta.|Pode fechar este separador. O PC continua enquanto a app estiver aberta.
Encuadre|Enquadrament|Framing|Cadrage|Inquadratura|Enquadramento
Golpe de cámara|Cop de càmera|Camera punch|Coup de caméra|Colpo di camera|Batida de câmara
Tarjeta|Targeta|Card|Carte|Scheda|Cartão
Comparación|Comparació|Comparison|Comparaison|Confronto|Comparação
Arco de sonidos|Arc de sons|Sound arc|Arc de sons|Arco di suoni|Arco de sons
Destello de luz|Espurna de llum|Light flash|Éclat de lumière|Lampo di luce|Clarão de luz
Círculo|Cercle|Circle|Cercle|Cerchio|Círculo
Cristal roto|Vidre trencat|Broken glass|Verre brisé|Vetro rotto|Vidro partido
Cierre en círculo|Tancament en cercle|Circle close|Fermeture en cercle|Chiusura a cerchio|Fecho em círculo
Subida|Pujada|Riser|Montée|Salita|Subida
Golpe|Cop|Hit|Coup|Colpo|Batida
Teclado|Teclat|Keyboard|Clavier|Tastiera|Teclado
Cámara|Càmera|Camera|Caméra|Camera|Câmara
Clic|Clic|Click|Clic|Clic|Clique
Roce|Frec|Swish|Frôlement|Fruscio|Roçar
Aire|Aire|Whoosh|Souffle|Aria|Ar
Brillo|Brillantor|Shine|Éclat|Brillio|Brilho
Cristal|Vidre|Glass|Verre|Vetro|Vidro
Crujido|Cruixit|Crack|Craquement|Scricchiolio|Estalido
Aviso|Avís|Alert|Alerte|Avviso|Aviso
Hace falta más de un plano para una transición.|Cal més d'un pla per a una transició.|A transition needs more than one shot.|Il faut plus d'un plan pour une transition.|Serve più di un'inquadratura per una transizione.|É preciso mais de um plano para uma transição.
Ese plano es demasiado corto para una tarjeta. Pon el vídeo en un plano más largo.|Aquest pla és massa curt per a una targeta. Posa el vídeo en un pla més llarg.|That shot is too short for a card. Move the video to a longer shot.|Ce plan est trop court pour une carte. Place la vidéo sur un plan plus long.|Questa inquadratura è troppo corta per una scheda. Vai a una più lunga.|Esse plano é curto demais para um cartão. Ponha o vídeo num plano mais longo.
Título|Títol|Title|Titre|Titolo|Título
nuevo|nou|new|nouveau|nuovo|novo
escribe|escriu|write|écris|scrivi|escreva
aquí|aquí|here|ici|qui|aqui
Tu título|El teu títol|Your title|Ton titre|Il tuo titolo|O seu título
Lo has añadido tú|Ho has afegit tu|You added it|Tu l'as ajouté|L'hai aggiunto tu|Foi adicionado por si
Vídeo. Arrastra un subtítulo para moverlo, o muévelo con las flechas|Vídeo. Arrossega un subtítol per moure'l, o mou-lo amb les fletxes|Video. Drag a caption to move it, or use the arrow keys|Vidéo. Fais glisser un sous-titre ou déplace-le avec les flèches|Video. Trascina un sottotitolo per spostarlo, o usa le frecce|Vídeo. Arraste uma legenda para a mover, ou use as setas
Momento del vídeo|Moment del vídeo|Video position|Moment de la vidéo|Momento del video|Momento do vídeo
Vídeo|Vídeo|Video|Vidéo|Video|Vídeo
Reproducir|Reproduir|Play|Lire|Riproduci|Reproduzir
Sonido|So|Sound|Son|Suono|Som
Pausa|Pausa|Pause|Pause|Pausa|Pausa
Preparando tu vídeo|Preparant el teu vídeo|Preparing your video|Préparation de ta vidéo|Preparazione del tuo video|A preparar o seu vídeo
Todo|Tot|All|Tout|Tutto|Tudo
Más|Més|More|Plus|Altro|Mais
No se ha podido hacer|No s'ha pogut fer|That didn't work|Impossible|Non riuscito|Não foi possível
He ajustado esto solo|He ajustat això sol|I adjusted this automatically|Ajusté automatiquement|Ho sistemato da solo|Ajustei isto sozinho
Conviene mirar esto|Convé mirar això|Worth checking|À vérifier|Meglio controllare|Convém ver isto
Arrastra los subtítulos encima del vídeo. Se guardan solos.|Arrossega els subtítols damunt del vídeo. Es guarden sols.|Drag the captions on the video. They save themselves.|Fais glisser les sous-titres sur la vidéo. Tout s'enregistre tout seul.|Trascina i sottotitoli sul video. Si salvano da soli.|Arraste as legendas sobre o vídeo. Guardam-se sozinhas.
Mira el aviso de arriba de la lista.|Mira l'avís de dalt de la llista.|See the notice at the top of the list.|Regarde l'avis en haut de la liste.|Guarda l'avviso in cima alla lista.|Veja o aviso no topo da lista.
Activar {0}|Activar {0}|Turn on {0}|Activer {0}|Attiva {0}|Ativar {0}
Palabra {0}|Paraula {0}|Word {0}|Mot {0}|Parola {0}|Palavra {0}
Tamaño de {0}|Mida de {0}|Size of {0}|Taille de {0}|Dimensione di {0}|Tamanho de {0}
Cursiva|Cursiva|Accent|Accentué|Corsivo|Itálico
Grande|Gran|Big|Grand|Grande|Grande
Tamaño|Mida|Size|Taille|Dimensione|Tamanho
Centrar|Centrar|Center|Centrer|Centra|Centrar
Todos los subtítulos están ahora en este sitio.|Tots els subtítols són ara en aquest lloc.|All captions are now in this position.|Tous les sous-titres sont maintenant ici.|Tutti i sottotitoli ora sono qui.|Todas as legendas estão agora neste sítio.
Poner todos aquí|Posar-los tots aquí|Put them all here|Tous les mettre ici|Metti tutti qui|Pôr todas aqui
Detrás de mí|Darrere meu|Behind me|Derrière moi|Dietro di me|Atrás de mim
Aquí hay un gráfico y no se ve el fondo.|Aquí hi ha un gràfic i no es veu el fons.|There's a graphic here, so the background isn't visible.|Il y a un graphisme ici, le fond n'est pas visible.|Qui c'è una grafica e lo sfondo non si vede.|Aqui há um gráfico e não se vê o fundo.
Se va|Se'n va|Leaves|Part|Esce|Sai
antes|abans|earlier|avant|prima|antes
después|després|later|après|dopo|depois
Zoom|Zoom|Zoom|Zoom|Zoom|Zoom
Se acerca despacio|S'apropa a poc a poc|Slow push in|Se rapproche lentement|Si avvicina piano|Aproxima-se devagar
Fuerza|Força|Strength|Force|Forza|Força
Cantidad de color|Quantitat de color|Amount of color|Quantité de couleur|Quantità di colore|Quantidade de cor
Que el color entre con una línea de luz|Que el color entri amb una línia de llum|Bring the color in with a line of light|Faire entrer la couleur avec une ligne de lumière|Fai entrare il colore con una linea di luce|A cor entra com uma linha de luz
Tipo|Tipus|Type|Type|Tipo|Tipo
En qué corte|En quin tall|At which cut|À quelle coupe|In quale taglio|Em que corte
Rótulo|Rètol|Label|Libellé|Etichetta|Rótulo
Etiqueta|Etiqueta|Tag|Étiquette|Targhetta|Etiqueta
Altura|Alçada|Height|Hauteur|Altezza|Altura
Arriba|A dalt|Top|En haut|Sopra|Em cima
Abajo|A baix|Bottom|En bas|Sotto|Em baixo
La ventana de arriba enseña tu vídeo original desde el segundo|La finestra de dalt ensenya el teu vídeo original des del segon|The top window shows your original video from second|La fenêtre du haut montre ta vidéo originale à partir de la seconde|La finestra in alto mostra il video originale dal secondo|A janela de cima mostra o vídeo original a partir do segundo
el mismo momento|el mateix moment|the same moment|le même moment|lo stesso momento|o mesmo momento
Mover|Moure|Move|Déplacer|Sposta|Mover
Al punto del vídeo|Al punt del vídeo|To the current position|À la position actuelle|Al punto del video|Para o ponto do vídeo
Suena en {0}|Sona a {0}|Plays at {0}|Joué à {0}|Suona a {0}|Soa em {0}
Volumen|Volum|Volume|Volume|Volume|Volume
Oír|Sentir|Play|Écouter|Ascolta|Ouvir
Añadir sonido|Afegir so|Add sound|Ajouter un son|Aggiungi suono|Adicionar som
Música de fondo|Música de fons|Background music|Musique de fond|Musica di sottofondo|Música de fundo
Poner música|Posar música|Add music|Mettre de la musique|Metti la musica|Pôr música
Empezar otra vez|Tornar a començar|Start over|Recommencer|Ricominciare|Começar de novo
Cambiar las respuestas|Canviar les respostes|Change the answers|Changer les réponses|Cambia le risposte|Mudar as respostas
Se vuelve al montaje automático y se pierden tus cambios. ¿Seguir?|Es torna al muntatge automàtic i es perden els teus canvis. Vols seguir?|This goes back to the automatic edit and you lose your changes. Continue?|Retour au montage automatique, tes changements sont perdus. Continuer ?|Si torna al montaggio automatico e si perdono le modifiche. Continuare?|Volta-se à montagem automática e perdem-se as alterações. Continuar?
Volver al automático|Tornar a l'automàtic|Back to automatic|Revenir à l'automatique|Torna all'automatico|Voltar ao automático
Recuperar la versión anterior|Recuperar la versió anterior|Restore the previous version|Récupérer la version précédente|Recupera la versione precedente|Recuperar a versão anterior
Que lo dirija una IA|Que el dirigeixi una IA|Let an AI direct it|Laisser une IA diriger|Fallo dirigere a un'IA|Deixar uma IA dirigir
Opcional. La app no se conecta a ninguna IA. Copias el encargo, lo pegas en Claude y traes aquí lo que responda. El encargo lleva lo que dices en el vídeo, no las imágenes.|Opcional. L'app no es connecta a cap IA. Copies l'encàrrec, l'enganxes a Claude i portes aquí la resposta. L'encàrrec porta el que dius al vídeo, no les imatges.|Optional. The app doesn't connect to any AI. Copy the brief, paste it into Claude and bring the answer back here. The brief contains what you say in the video, not the images.|Facultatif. L'app ne se connecte à aucune IA. Copie la consigne, colle-la dans Claude et rapporte la réponse ici. Elle contient ce que tu dis dans la vidéo, pas les images.|Facoltativo. L'app non si collega a nessuna IA. Copia l'incarico, incollalo in Claude e porta qui la risposta. Contiene ciò che dici nel video, non le immagini.|Opcional. A app não se liga a nenhuma IA. Copie o pedido, cole-o no Claude e traga para aqui a resposta. O pedido leva o que diz no vídeo, não as imagens.
No he podido preparar el encargo.|No he pogut preparar l'encàrrec.|I couldn't prepare the brief.|Je n'ai pas pu préparer la consigne.|Non sono riuscito a preparare l'incarico.|Não consegui preparar o pedido.
Encargo copiado. Pégalo en Claude.|Encàrrec copiat. Enganxa'l a Claude.|Brief copied. Paste it into Claude.|Consigne copiée. Colle-la dans Claude.|Incarico copiato. Incollalo in Claude.|Pedido copiado. Cole-o no Claude.
1. Copiar el encargo|1. Copiar l'encàrrec|1. Copy the brief|1. Copier la consigne|1. Copia l'incarico|1. Copiar o pedido
Copiado. Pégalo en la misma conversación.|Copiat. Enganxa-ho a la mateixa conversa.|Copied. Paste it in the same conversation.|Copié. Colle-le dans la même conversation.|Copiato. Incollalo nella stessa conversazione.|Copiado. Cole-o na mesma conversa.
Copiar la corrección|Copiar la correcció|Copy the correction|Copier la correction|Copia la correzione|Copiar a correção
2. Pega aquí la respuesta|2. Enganxa aquí la resposta|2. Paste the answer here|2. Colle la réponse ici|2. Incolla qui la risposta|2. Cole aqui a resposta
Pega primero la respuesta.|Enganxa primer la resposta.|Paste the answer first.|Colle d'abord la réponse.|Incolla prima la risposta.|Cole primeiro a resposta.
3. Montar con ese plan|3. Muntar amb aquest pla|3. Edit with that plan|3. Monter avec ce plan|3. Monta con questo piano|3. Montar com esse plano
Texto|Text|Text|Texte|Testo|Texto
Lo que tú escribas|El que tu escriguis|Whatever you write|Ce que tu écris|Quello che scrivi tu|O que escrever
Un zoom rápido que vuelve|Un zoom ràpid que torna|A quick zoom in and back|Un zoom rapide aller-retour|Uno zoom rapido che torna|Um zoom rápido que volta
La imagen acusa un golpe|La imatge acusa un cop|The picture takes a hit|L'image encaisse un choc|L'immagine accusa un colpo|A imagem sente uma batida
Tapa un corte con luz|Tapa un tall amb llum|Covers a cut with light|Cache une coupe avec de la lumière|Copre un taglio con la luce|Tapa um corte com luz
El plano nuevo se abre en círculo|El pla nou s'obre en cercle|The new shot opens in a circle|Le nouveau plan s'ouvre en cercle|La nuova inquadratura si apre a cerchio|O plano novo abre em círculo
La pantalla se rompe|La pantalla es trenca|The screen shatters|L'écran se brise|Lo schermo si rompe|O ecrã parte-se
Tu plano encoge sobre tu color|El teu pla s'encongeix sobre el teu color|Your shot shrinks over your color|Ton plan rétrécit sur ta couleur|La tua inquadratura si rimpicciolisce sul tuo colore|O seu plano encolhe sobre a sua cor
Dos ventanas: antes y después|Dues finestres: abans i després|Two windows: before and after|Deux fenêtres : avant et après|Due finestre: prima e dopo|Duas janelas: antes e depois
Enseña los efectos que suenan|Ensenya els efectes que sonen|Shows the sound effects playing|Montre les effets sonores|Mostra gli effetti che suonano|Mostra os efeitos que soam
Título y botón que se pulsa|Títol i botó que es prem|Title and a button being pressed|Titre et bouton pressé|Titolo e pulsante che si preme|Título e botão que se prime
Añadir|Afegir|Add|Ajouter|Aggiungi|Adicionar
Deshacer|Desfer|Undo|Annuler|Annulla|Anular
Guardando…|Guardant…|Saving…|Enregistrement…|Salvataggio…|A guardar…
Guardado|Guardat|Saved|Enregistré|Salvato|Guardado
Descargando tu vídeo.|Baixant el teu vídeo.|Downloading your video.|Téléchargement de ta vidéo.|Download del tuo video.|A transferir o seu vídeo.
Hay una palabra vacía.|Hi ha una paraula buida.|One of the words is empty.|Un mot est vide.|C'è una parola vuota.|Há uma palavra vazia.
Idioma de la app|Idioma de l'app|App language|Langue de l'app|Lingua dell'app|Língua da app
Electrónica alegre|Electrònica alegre|Upbeat electronic|Électro joyeuse|Elettronica allegra|Eletrónica alegre
Electrónica potente|Electrònica potent|Powerful electronic|Électro puissante|Elettronica potente|Eletrónica potente
Funk y ritmo|Funk i ritme|Funk and groove|Funk et groove|Funk e ritmo|Funk e ritmo
Con impulso|Amb impuls|Driving|Avec élan|Con slancio|Com impulso
Divertida|Divertida|Fun|Amusante|Divertente|Divertida
Misterio y travesura|Misteri i entremaliadura|Mystery and mischief|Mystère et malice|Mistero e malizia|Mistério e travessura
Épica|Èpica|Epic|Épique|Epica|Épica
Escuchar|Escoltar|Listen to|Écouter|Ascolta|Ouvir
Escuchar {0}|Escoltar {0}|Listen to {0}|Écouter {0}|Ascolta {0}|Ouvir {0}
solo para YouTube|només per a YouTube|YouTube only|YouTube uniquement|solo per YouTube|só para YouTube
Elegida|Triada|Selected|Choisie|Scelta|Escolhida
Avanzar en la canción|Avançar a la cançó|Seek in the song|Avancer dans la chanson|Avanza nella canzone|Avançar na música
Sin música|Sense música|No music|Sans musique|Senza musica|Sem música
Que elija la app|Que triï l'app|Let the app choose|Laisser l'app choisir|Scelga l'app|A app escolhe
En cola|En cua|In line|En file d'attente|In coda|Em fila
Empezando|Començant|Starting|Démarrage|Inizio|A começar
Escuchando lo que dices|Escoltant el que dius|Listening to what you say|Écoute de ce que tu dis|Ascolto di ciò che dici|A ouvir o que diz
Montando el vídeo|Muntant el vídeo|Editing the video|Montage de la vidéo|Montaggio del video|A montar o vídeo
Mirando y escuchando tu vídeo|Mirant i escoltant el teu vídeo|Watching and listening to your video|Analyse de ta vidéo|Analisi del tuo video|A ver e ouvir o seu vídeo
Decidiendo cortes, textos y efectos|Decidint talls, textos i efectes|Deciding cuts, text and effects|Choix des coupes, textes et effets|Scelta di tagli, testi ed effetti|A decidir cortes, textos e efeitos
Revisando fotograma a fotograma|Revisant fotograma a fotograma|Checking frame by frame|Vérification image par image|Controllo fotogramma per fotogramma|A rever fotograma a fotograma
Corrigiendo, vuelta {0} de {1}|Corregint, volta {0} de {1}|Correcting, round {0} of {1}|Correction, passage {0} sur {1}|Correzione, giro {0} di {1}|A corrigir, volta {0} de {1}
Preparando el vídeo|Preparant el vídeo|Preparing the video|Préparation de la vidéo|Preparazione del video|A preparar o vídeo
Ese proyecto no existe.|Aquest projecte no existeix.|That project doesn't exist.|Ce projet n'existe pas.|Questo progetto non esiste.|Esse projeto não existe.
Has parado el montaje.|Has aturat el muntatge.|You stopped the edit.|Tu as arrêté le montage.|Hai fermato il montaggio.|Parou a montagem.
El proceso se ha parado.|El procés s'ha aturat.|The process stopped.|Le processus s'est arrêté.|Il processo si è fermato.|O processo parou.
No he podido escuchar uno de los clips. Quítalo o vuelve a subirlo.|No he pogut escoltar un dels clips. Treu-lo o torna'l a pujar.|I couldn't transcribe one of the clips. Remove it or upload it again.|Je n'ai pas pu écouter un des clips. Retire-le ou renvoie-le.|Non sono riuscito ad ascoltare una clip. Toglila o ricaricala.|Não consegui ouvir um dos clipes. Remova-o ou envie-o de novo.
Se cerró la app a mitad del montaje. Vuelve a montarlo.|Es va tancar l'app a mig muntatge. Torna'l a muntar.|The app closed halfway through. Make it again.|L'app s'est fermée pendant le montage. Relance-le.|L'app si è chiusa a metà montaggio. Rimontalo.|A app fechou a meio da montagem. Monte de novo.
Se cerró la app a medias. Vuelve a montarlo.|Es va tancar l'app a mitges. Torna'l a muntar.|The app closed halfway through. Make it again.|L'app s'est fermée en cours de route. Relance le montage.|L'app si è chiusa a metà. Rimontalo.|A app fechou a meio. Monte de novo.
El archivo está vacío, es demasiado grande o no queda sitio en el PC.|L'arxiu està buit, és massa gran o no queda espai al PC.|The file is empty, too large, or the PC is out of space.|Le fichier est vide, trop gros, ou le PC n'a plus de place.|Il file è vuoto, troppo grande o non c'è spazio sul PC.|O ficheiro está vazio, é grande demais ou não há espaço no PC.
Espera a que termine el montaje.|Espera que acabi el muntatge.|Wait until the edit is finished.|Attends la fin du montage.|Aspetta che finisca il montaggio.|Espere que a montagem termine.
Espera a que termine.|Espera que acabi.|Wait until it's finished.|Attends la fin.|Aspetta che finisca.|Espere que termine.
Esa música no vale. Usa MP3, WAV o M4A.|Aquesta música no val. Fes servir MP3, WAV o M4A.|That music file doesn't work. Use MP3, WAV or M4A.|Cette musique ne convient pas. Utilise MP3, WAV ou M4A.|Questa musica non va bene. Usa MP3, WAV o M4A.|Essa música não serve. Use MP3, WAV ou M4A.
Ese archivo no tiene sonido.|Aquest arxiu no té so.|That file has no sound.|Ce fichier n'a pas de son.|Questo file non ha audio.|Esse ficheiro não tem som.
Sube el audio.|Puja l'àudio.|Upload the audio.|Ajoute l'audio.|Carica l'audio.|Envie o áudio.
Sube al menos un vídeo.|Puja almenys un vídeo.|Upload at least one video.|Ajoute au moins une vidéo.|Carica almeno un video.|Envie pelo menos um vídeo.
«{0}» no es un audio que pueda leer.|«{0}» no és un àudio que pugui llegir.|“{0}” isn't an audio file I can read.|« {0} » n'est pas un audio lisible.|«{0}» non è un audio che posso leggere.|«{0}» não é um áudio que consiga ler.
«{0}» no es un vídeo que pueda leer.|«{0}» no és un vídeo que pugui llegir.|“{0}” isn't a video I can read.|« {0} » n'est pas une vidéo lisible.|«{0}» non è un video che posso leggere.|«{0}» não é um vídeo que consiga ler.
«{0}» no es una imagen que pueda leer.|«{0}» no és una imatge que pugui llegir.|“{0}” isn't an image I can read.|« {0} » n'est pas une image lisible.|«{0}» non è un'immagine che posso leggere.|«{0}» não é uma imagem que consiga ler.
No puedo leer «{0}».|No puc llegir «{0}».|I can't read “{0}”.|Je ne peux pas lire « {0} ».|Non riesco a leggere «{0}».|Não consigo ler «{0}».
No puedo leer «{0}». Prueba a guardarla como JPG o PNG.|No puc llegir «{0}». Prova de guardar-la com a JPG o PNG.|I can't read “{0}”. Try saving it as JPG or PNG.|Je ne peux pas lire « {0} ». Essaie en JPG ou PNG.|Non riesco a leggere «{0}». Prova a salvarla in JPG o PNG.|Não consigo ler «{0}». Tente guardá-la como JPG ou PNG.
Estudio no está instalado en este ordenador.|Estudi no està instal·lat en aquest ordinador.|Studio isn't installed on this computer.|Studio n'est pas installé sur cet ordinateur.|Studio non è installato su questo computer.|O Estúdio não está instalado neste computador.
De momento, Estudio llega hasta 10 minutos.|De moment, Estudi arriba fins a 10 minuts.|For now, Studio handles up to 10 minutes.|Pour l'instant, Studio va jusqu'à 10 minutes.|Per ora Studio arriva a 10 minuti.|Por agora, o Estúdio vai até 10 minutos.
Windows tiene cogido algún archivo. Prueba otra vez en un momento.|Windows té agafat algun arxiu. Torna-ho a provar d'aquí a un moment.|Windows is using one of the files. Try again in a moment.|Windows utilise un fichier. Réessaie dans un instant.|Windows sta usando un file. Riprova tra un momento.|O Windows está a usar um ficheiro. Tente de novo daqui a pouco.
No hay una versión anterior.|No hi ha cap versió anterior.|There's no previous version.|Il n'y a pas de version précédente.|Non c'è una versione precedente.|Não há versão anterior.
No queda nada que montar: has quitado todas las frases.|No queda res per muntar: has tret totes les frases.|There's nothing left to edit: you removed every sentence.|Il ne reste rien à monter : tu as retiré toutes les phrases.|Non resta nulla da montare: hai tolto tutte le frasi.|Não resta nada para montar: removeu todas as frases.
No puedo leer una de las imágenes. Quítala y vuelve a subirla.|No puc llegir una de les imatges. Treu-la i torna-la a pujar.|I can't read one of the images. Remove it and upload it again.|Je ne peux pas lire une des images. Retire-la et renvoie-la.|Non riesco a leggere un'immagine. Toglila e ricaricala.|Não consigo ler uma das imagens. Remova-a e envie-a de novo.
No puedo leer uno de los vídeos. Quítalo o vuelve a subirlo.|No puc llegir un dels vídeos. Treu-lo o torna'l a pujar.|I can't read one of the videos. Remove it or upload it again.|Je ne peux pas lire une des vidéos. Retire-la ou renvoie-la.|Non riesco a leggere un video. Toglilo o ricaricalo.|Não consigo ler um dos vídeos. Remova-o ou envie-o de novo.
No se pudo guardar el vídeo.|No s'ha pogut guardar el vídeo.|The video couldn't be saved.|La vidéo n'a pas pu être enregistrée.|Impossibile salvare il video.|Não foi possível guardar o vídeo.
Algo ha fallado al montar. {0}|Alguna cosa ha fallat en muntar. {0}|Something went wrong while editing. {0}|Le montage a échoué. {0}|Qualcosa è andato storto nel montaggio. {0}|Algo falhou na montagem. {0}
El plan que has pegado tiene fallos. Copia el mensaje de corrección y dáselo a la misma IA.|El pla que has enganxat té errors. Copia el missatge de correcció i dona'l a la mateixa IA.|The plan you pasted has mistakes. Copy the correction and give it to the same AI.|Le plan collé contient des erreurs. Copie la correction et donne-la à la même IA.|Il piano incollato ha errori. Copia la correzione e dalla alla stessa IA.|O plano que colou tem erros. Copie a correção e dê-a à mesma IA.
Da a todo el vídeo el color del tema y separa a la persona del fondo|Dona a tot el vídeo el color del tema i separa la persona del fons|Gives the whole video its color and separates the person from the background|Donne sa couleur à toute la vidéo et détache la personne du fond|Dà a tutto il video il suo colore e stacca la persona dallo sfondo|Dá a cor a todo o vídeo e separa a pessoa do fundo
Abre con el plano general|Obre amb el pla general|Opens with the wide shot|Ouvre avec le plan large|Apre con il campo largo|Abre com o plano geral
Tapa el salto del corte|Tapa el salt del tall|Hides the jump of the cut|Cache le saut de la coupe|Copre il salto del taglio|Tapa o salto do corte
Empieza otra idea|Comença una altra idea|A new idea starts|Une autre idée commence|Inizia un'altra idea|Começa outra ideia
Abre con el plano general: {0}|Obre amb el pla general: {0}|Opens with the wide shot: {0}|Ouvre avec le plan large : {0}|Apre con il campo largo: {0}|Abre com o plano geral: {0}
Tapa el salto del corte: {0}|Tapa el salt del tall: {0}|Hides the jump of the cut: {0}|Cache le saut de la coupe : {0}|Copre il salto del taglio: {0}|Tapa o salto do corte: {0}
Empieza otra idea: {0}|Comença una altra idea: {0}|A new idea starts: {0}|Une autre idée commence : {0}|Inizia un'altra idea: {0}|Começa outra ideia: {0}
Se lee lo que dice: {0}|Es llegeix el que diu: {0}|Shows what's said: {0}|On lit ce qui est dit : {0}|Si legge ciò che dice: {0}|Lê-se o que diz: {0}
{0}; va detrás porque hay sitio sobre la cabeza|{0}; va darrere perquè hi ha lloc sobre el cap|{0}; it goes behind because there's room above the head|{0} ; placé derrière car il y a de la place au-dessus de la tête|{0}; va dietro perché c'è spazio sopra la testa|{0}; vai atrás porque há espaço sobre a cabeça
«{0}» es la palabra con más peso de: {1}|«{0}» és la paraula amb més pes de: {1}|“{0}” is the strongest word in: {1}|« {0} » est le mot le plus fort de : {1}|«{0}» è la parola più forte di: {1}|«{0}» é a palavra com mais peso de: {1}
«{0}» es el nombre propio de: {1}|«{0}» és el nom propi de: {1}|“{0}” is the name in: {1}|« {0} » est le nom propre de : {1}|«{0}» è il nome proprio di: {1}|«{0}» é o nome próprio de: {1}
«{0}» es el dato de: {1}|«{0}» és la dada de: {1}|“{0}” is the figure in: {1}|« {0} » est le chiffre de : {1}|«{0}» è il dato di: {1}|«{0}» é o dado de: {1}
La mano señala al decir «{0}»|La mà assenyala en dir «{0}»|The hand points when saying “{0}”|La main pointe en disant « {0} »|La mano indica dicendo «{0}»|A mão aponta ao dizer «{0}»
La mano frena en seco al decir «{0}»|La mà frena en sec en dir «{0}»|The hand stops dead when saying “{0}”|La main s'arrête net en disant « {0} »|La mano si ferma di colpo dicendo «{0}»|A mão para de repente ao dizer «{0}»
En este fotograma la mano frena al decir «{0}»: la imagen acusa el golpe desde ese punto|En aquest fotograma la mà frena en dir «{0}»: la imatge acusa el cop des d'aquest punt|The hand stops here when saying “{0}”: the picture takes the hit from that point|La main s'arrête ici en disant « {0} » : l'image encaisse le choc depuis ce point|Qui la mano si ferma dicendo «{0}»: l'immagine accusa il colpo da quel punto|Aqui a mão para ao dizer «{0}»: a imagem sente a batida a partir desse ponto
Una sola llamada a la acción, cuando ya se ha dicho todo|Una sola crida a l'acció, quan ja s'ha dit tot|A single call to action, once everything has been said|Un seul appel à l'action, une fois tout dit|Un solo invito all'azione, quando si è detto tutto|Um só apelo à ação, quando já se disse tudo
El círculo se cierra sobre el botón: es lo último que se ve|El cercle es tanca sobre el botó: és l'últim que es veu|The circle closes on the button: it's the last thing you see|Le cercle se ferme sur le bouton : c'est la dernière chose qu'on voit|Il cerchio si chiude sul pulsante: è l'ultima cosa che si vede|O círculo fecha sobre o botão: é a última coisa que se vê
Se acaba el vídeo: el círculo se cierra sobre la cara y el nombre|S'acaba el vídeo: el cercle es tanca sobre la cara i el nom|The video ends: the circle closes on the face and name|La vidéo se termine : le cercle se ferme sur le visage et le nom|Il video finisce: il cerchio si chiude sul viso e sul nome|O vídeo acaba: o círculo fecha sobre o rosto e o nome
Cambia de tema: {0}; el plano nuevo se abre desde la cara|Canvia de tema: {0}; el pla nou s'obre des de la cara|Change of topic: {0}; the new shot opens from the face|Changement de sujet : {0} ; le nouveau plan s'ouvre depuis le visage|Cambia argomento: {0}; la nuova inquadratura si apre dal viso|Muda de tema: {0}; o plano novo abre a partir do rosto
Cambia de tema: {0}; el corte cae en el blanco|Canvia de tema: {0}; el tall cau al blanc|Change of topic: {0}; the cut lands on the white|Changement de sujet : {0} ; la coupe tombe sur le blanc|Cambia argomento: {0}; il taglio cade sul bianco|Muda de tema: {0}; o corte cai no branco
Se acaba el gancho y empieza la explicación: {0}; el corte cae en el blanco|S'acaba el ganxo i comença l'explicació: {0}; el tall cau al blanc|The hook ends and the explanation begins: {0}; the cut lands on the white|L'accroche se termine et l'explication commence : {0} ; la coupe tombe sur le blanc|Finisce il gancio e inizia la spiegazione: {0}; il taglio cade sul bianco|Acaba o gancho e começa a explicação: {0}; o corte cai no branco
La mano frena en seco y rompe el cristal: detrás aparece otro bloque, {0}|La mà frena en sec i trenca el vidre: darrere apareix un altre bloc, {0}|The hand stops dead and breaks the glass: another part appears behind it, {0}|La main s'arrête net et brise le verre : une autre partie apparaît derrière, {0}|La mano si ferma di colpo e rompe il vetro: dietro appare un'altra parte, {0}|A mão para de repente e parte o vidro: atrás aparece outra parte, {0}
he movido {0}|he mogut {0}|I moved {0}|j'ai déplacé {0}|ho spostato {0}|movi {0}
{0} va en pequeño porque en grande no se leía bien|{0} va en petit perquè en gran no es llegia bé|{0} is small because it wasn't readable in large type|{0} est en petit car illisible en grand|{0} è in piccolo perché in grande non si leggeva bene|{0} fica em pequeno porque em grande não se lia bem
he quitado: {0}|he tret: {0}|I removed: {0}|j'ai retiré : {0}|ho tolto: {0}|removi: {0}
{0} y {1}: dos textos a la vez ({2}); solo se pueden cruzar 3 fotogramas|{0} i {1}: dos textos alhora; només es poden creuar un instant|{0} and {1}: two texts at once; they can only overlap for an instant|{0} et {1} : deux textes en même temps ; ils ne peuvent se croiser qu'un instant|{0} e {1}: due testi insieme; possono incrociarsi solo un istante|{0} e {1}: dois textos ao mesmo tempo; só se podem cruzar um instante
{0} y {1}: dos gráficos a la vez; quita uno o muévelo|{0} i {1}: dos gràfics alhora; treu-ne un o mou-lo|{0} and {1}: two graphics at once; remove or move one|{0} et {1} : deux graphismes en même temps ; retires-en un ou déplace-le|{0} e {1}: due grafiche insieme; togline una o spostala|{0} e {1}: dois gráficos ao mesmo tempo; remova ou mova um
{0} y {1}: dos transiciones especiales en {2} s; como mucho una cada 10|{0} i {1}: dues transicions especials en {2} s; com a molt una cada 10|{0} and {1}: two special transitions within {2} s; at most one every 10|{0} et {1} : deux transitions spéciales en {2} s ; au plus une toutes les 10|{0} e {1}: due transizioni speciali in {2} s; al massimo una ogni 10|{0} e {1}: duas transições especiais em {2} s; no máximo uma a cada 10
{0}: no puede haber subtítulos sobre la pantalla final|{0}: no hi pot haver subtítols sobre la pantalla final|{0}: captions can't go over the end screen|{0} : pas de sous-titres sur l'écran de fin|{0}: non ci possono essere sottotitoli sulla schermata finale|{0}: não pode haver legendas sobre o ecrã final
{0}: con el plano en tarjeta no hay fondo; el texto debe ir delante|{0}: amb el pla en targeta no hi ha fons; el text ha d'anar davant|{0}: a card has no background, so the text must go in front|{0} : une carte n'a pas de fond ; le texte doit être devant|{0}: con la scheda non c'è sfondo; il testo deve stare davanti|{0}: com o cartão não há fundo; o texto deve ir à frente
{0}: en la comparación no hay fondo; el texto debe ir delante|{0}: a la comparació no hi ha fons; el text ha d'anar davant|{0}: the comparison has no background, so the text must go in front|{0} : la comparaison n'a pas de fond ; le texte doit être devant|{0}: nel confronto non c'è sfondo; il testo deve stare davanti|{0}: na comparação não há fundo; o texto deve ir à frente
{0} suena igual dos veces seguidas ({1}); cambia el archivo o el tono|{0} sona igual dues vegades seguides; canvia el so|{0} plays the same twice in a row; change the sound|{0} se répète deux fois de suite ; change le son|{0} suona uguale due volte di fila; cambia il suono|{0} soa igual duas vezes seguidas; mude o som
Tu voz|La teva veu|Your voice|Ta voix|La tua voce|A sua voz
Limpiar la voz|Neteja la veu|Clean up the voice|Nettoyer la voix|Pulisci la voce|Limpar a voz
Quita el ruido de fondo y la hace más clara|Treu el soroll de fons i la fa més clara|Removes background noise and makes it clearer|Enlève le bruit de fond et la rend plus claire|Toglie il rumore di fondo e la rende più chiara|Tira o ruído de fundo e deixa-a mais clara
Quita el ruido de fondo y la hace más clara. Ponlo y quítalo con el vídeo en marcha para comparar.|Treu el soroll de fons i la fa més clara. Posa-ho i treu-ho amb el vídeo en marxa per comparar.|Removes background noise and makes it clearer. Switch it on and off while the video plays to compare.|Enlève le bruit de fond et la rend plus claire. Active et désactive pendant la lecture pour comparer.|Toglie il rumore di fondo e la rende più chiara. Attivalo e disattivalo durante la riproduzione per confrontare.|Tira o ruído de fundo e deixa-a mais clara. Ligue e desligue com o vídeo a correr para comparar.
Cambia lo que quieras, también con el vídeo en marcha: se ve y se oye al momento, y se guarda solo.|Canvia el que vulguis, també amb el vídeo en marxa: es veu i se sent al moment, i es desa sol.|Change anything, even while the video plays: you see and hear it right away, and it saves by itself.|Change ce que tu veux, même pendant la lecture : tu le vois et l'entends tout de suite, et tout s'enregistre seul.|Cambia ciò che vuoi, anche durante la riproduzione: si vede e si sente subito, e si salva da solo.|Mude o que quiser, mesmo com o vídeo a correr: vê e ouve logo, e guarda-se sozinho.
Todo cambia al momento, también con el vídeo en marcha.|Tot canvia al moment, també amb el vídeo en marxa.|Everything changes right away, even while the video plays.|Tout change tout de suite, même pendant la lecture.|Tutto cambia subito, anche durante la riproduzione.|Tudo muda logo, mesmo com o vídeo a correr.
Para los fondos y los gráficos.|Per als fons i els gràfics.|For backgrounds and graphics.|Pour les fonds et les graphiques.|Per gli sfondi e la grafica.|Para os fundos e os gráficos.
Ajustar a mano|Ajusta-ho a mà|Fine-tune|Régler à la main|Regola a mano|Ajustar à mão
Quitar mis ajustes|Treu els meus ajustos|Remove my adjustments|Enlever mes réglages|Togli le mie regolazioni|Tirar os meus ajustes
Luz|Llum|Light|Lumière|Luce|Luz
Contraste|Contrast|Contrast|Contraste|Contrasto|Contraste
Viveza de los colores|Vivesa dels colors|Colour vividness|Vivacité des couleurs|Vivacità dei colori|Vivacidade das cores
Luz del fondo|Llum del fons|Background light|Lumière du fond|Luce dello sfondo|Luz do fundo
Bordes oscuros|Vores fosques|Dark edges|Bords sombres|Bordi scuri|Bordas escuras
Brillo suave|Brillantor suau|Soft glow|Lueur douce|Bagliore morbido|Brilho suave
Grano|Gra|Grain|Grain|Grana|Grão
Cuánto dura|Quant dura|How long it lasts|Durée|Quanto dura|Quanto dura
La canción empieza en|La cançó comença a|The song starts at|La chanson commence à|La canzone inizia a|A música começa em
Para cambiar el sitio, para el vídeo y arrastra el círculo que sale encima.|Per canviar el lloc, atura el vídeo i arrossega el cercle que surt a sobre.|To move it, pause the video and drag the circle on top.|Pour le déplacer, mets la vidéo en pause et fais glisser le cercle.|Per spostarlo, metti in pausa il video e trascina il cerchio.|Para mudar o sítio, pare o vídeo e arraste o círculo que aparece por cima.
También puedes arrastrarla en el vídeo, si está parado.|També la pots arrossegar al vídeo, si està aturat.|You can also drag it on the video while it is paused.|Tu peux aussi la faire glisser sur la vidéo en pause.|Puoi anche trascinarla sul video, se è in pausa.|Também a pode arrastar no vídeo, se estiver parado.
Es un ejemplo con tu vídeo. Cambia al momento con lo que eliges.|És un exemple amb el teu vídeo. Canvia al moment amb el que tries.|This is a sample made with your video. It changes right away with your choices.|C'est un exemple avec ta vidéo. Il change tout de suite selon tes choix.|È un esempio con il tuo video. Cambia subito con le tue scelte.|É um exemplo com o seu vídeo. Muda logo com o que escolher.
Preparando la vista previa…|Preparant la vista prèvia…|Getting the preview ready…|Préparation de l'aperçu…|Preparo l'anteprima…|A preparar a pré-visualização…
No he podido preparar la vista previa. Puedes montar igual.|No he pogut preparar la vista prèvia. Pots muntar igualment.|I couldn't get the preview ready. You can still edit the video.|Je n'ai pas pu préparer l'aperçu. Tu peux monter quand même.|Non ho potuto preparare l'anteprima. Puoi montare lo stesso.|Não consegui preparar a pré-visualização. Pode montar na mesma.
Preparando el editor|Preparant l'editor|Getting the editor ready|Préparation de l'éditeur|Preparo l'editor|A preparar o editor
Has vuelto a la versión anterior. Púlsalo otra vez para regresar.|Has tornat a la versió anterior. Prem-ho un altre cop per tornar.|You are back on the previous version. Press it again to return.|Tu es revenu à la version précédente. Appuie encore pour revenir.|Sei tornato alla versione precedente. Premilo di nuovo per tornare.|Voltou à versão anterior. Carregue outra vez para regressar.
Este navegador no puede dibujar el vídeo. Prueba con Chrome o Edge al día.|Aquest navegador no pot dibuixar el vídeo. Prova amb Chrome o Edge al dia.|This browser can't draw the video. Try an up-to-date Chrome or Edge.|Ce navigateur ne peut pas dessiner la vidéo. Essaie Chrome ou Edge à jour.|Questo browser non riesce a disegnare il video. Prova Chrome o Edge aggiornati.|Este navegador não consegue desenhar o vídeo. Tente o Chrome ou o Edge atualizados.
Algo no ha llegado bien. Prueba otra vez.|Alguna cosa no ha arribat bé. Torna-ho a provar.|Something didn't arrive properly. Try again.|Quelque chose est mal arrivé. Réessaie.|Qualcosa non è arrivato bene. Riprova.|Algo não chegou bem. Tente outra vez.
Este vídeo se ha vuelto a montar en otra ventana. Ábrelo otra vez.|Aquest vídeo s'ha tornat a muntar en una altra finestra. Obre'l un altre cop.|This video was edited again in another window. Open it again.|Cette vidéo a été remontée dans une autre fenêtre. Rouvre-la.|Questo video è stato rimontato in un'altra finestra. Riaprilo.|Este vídeo voltou a ser montado noutra janela. Abra-o outra vez.
Este vídeo está abierto en otra pestaña. Ciérrala y prueba otra vez.|Aquest vídeo està obert en una altra pestanya. Tanca-la i torna-ho a provar.|This video is open in another tab. Close it and try again.|Cette vidéo est ouverte dans un autre onglet. Ferme-le et réessaie.|Questo video è aperto in un'altra scheda. Chiudila e riprova.|Este vídeo está aberto noutro separador. Feche-o e tente outra vez.
así quedan tus|així queden els teus|this is how your|voici tes|ecco i tuoi|assim ficam os seus
textos|textos|captions look|textes|testi|textos
o también|o també|or even|ou bien|o anche|ou também
detrás|darrere|behind|derrière|dietro|atrás
Lo has parado.|Ho has aturat.|You stopped it.|Tu l'as arrêté.|L'hai fermato.|Parou-o.
Separándote del fondo|Separant-te del fons|Separating you from the background|Je te détache du fond|Ti separo dallo sfondo|A separá-lo do fundo
Midiendo la profundidad|Mesurant la profunditat|Measuring depth|Mesure de la profondeur|Misuro la profondità|A medir a profundidade
Siguiendo tu cara y tus manos|Seguint la teva cara i les teves mans|Tracking your face and hands|Suivi de ton visage et de tes mains|Seguo il tuo viso e le tue mani|A seguir o seu rosto e as suas mãos
Licencias y autores|Llicències i autors|Licences and authors|Licences et auteurs|Licenze e autori|Licenças e autores
Versión|Versió|Version|Version|Versione|Versão
Con los dos en la misma wifi. Si el ordenador pregunta si permites la conexión, di que sí.|Amb tots dos a la mateixa wifi. Si l'ordinador pregunta si permets la connexió, digues que sí.|With both on the same Wi-Fi. If the computer asks whether to allow the connection, say yes.|Avec les deux sur le même Wi-Fi. Si l'ordinateur demande d'autoriser la connexion, dis oui.|Con entrambi sulla stessa Wi-Fi. Se il computer chiede di consentire la connessione, rispondi di sì.|Com os dois na mesma rede Wi-Fi. Se o computador perguntar se permite a ligação, diga que sim.
Ver el código|Veure el codi|Show the code|Voir le code|Mostra il codice|Ver o código
Este ordenador no está conectado a ninguna red.|Aquest ordinador no està connectat a cap xarxa.|This computer isn't connected to any network.|Cet ordinateur n'est connecté à aucun réseau.|Questo computer non è connesso a nessuna rete.|Este computador não está ligado a nenhuma rede.
No he podido abrir el acceso desde el móvil. Prueba otra vez.|No he pogut obrir l'accés des del mòbil. Torna-ho a provar.|I couldn't open access from the phone. Try again.|Je n'ai pas pu ouvrir l'accès depuis le téléphone. Réessaie.|Non sono riuscito ad aprire l'accesso dal telefono. Riprova.|Não consegui abrir o acesso a partir do telemóvel. Tente outra vez.
Zoom {0} %|Zoom {0} %|Zoom {0}%|Zoom {0} %|Zoom {0}%|Zoom {0} %
Destello|Llampec|Flash|Flash|Lampo|Clarão
La imagen se aclara un instante|La imatge s'aclareix un instant|The picture brightens for an instant|L'image s'éclaircit un instant|L'immagine si schiarisce per un istante|A imagem clareia por um instante
Texto añadido|Text afegit|Added text|Texte ajouté|Testo aggiunto|Texto adicionado
De izquierda a derecha|D'esquerra a dreta|Left to right|De gauche à droite|Da sinistra a destra|Da esquerda para a direita
De arriba abajo|De dalt a baix|Top to bottom|De haut en bas|Dall'alto in basso|De cima para baixo
Volver a su sitio|Tornar al seu lloc|Back to its place|Remettre à sa place|Rimetti al suo posto|Voltar ao lugar
Volver al sitio automático|Tornar al lloc automàtic|Back to the automatic position|Revenir à la position automatique|Torna alla posizione automatica|Voltar à posição automática
Lo que pone|El que hi posa|What it says|Ce qui est écrit|Cosa c'è scritto|O que diz
Toca una palabra para destacarla|Toca una paraula per destacar-la|Tap a word to highlight it|Touche un mot pour le mettre en valeur|Tocca una parola per evidenziarla|Toque numa palavra para a destacar
Entra|Entra|Appears|Apparaît|Entra|Entra
Partir en dos|Partir en dos|Split in two|Couper en deux|Dividi in due|Dividir em dois
Unir con el siguiente|Unir amb el següent|Join with the next|Fusionner avec le suivant|Unisci al successivo|Juntar ao seguinte
Este tamaño en todos|Aquesta mida a tots|Use this size for all|Cette taille pour tous|Questa dimensione per tutti|Este tamanho em todos
Todos los subtítulos tienen ahora este tamaño.|Ara tots els subtítols tenen aquesta mida.|All captions now have this size.|Tous les sous-titres ont maintenant cette taille.|Tutti i sottotitoli hanno ora questa dimensione.|Todas as legendas têm agora este tamanho.
Tamaño de todos|Mida de tots|Size of all of them|Taille de tous|Dimensione di tutti|Tamanho de todos
Para el vídeo cuando se vea este texto.|Atura el vídeo quan es vegi aquest text.|Pause the video when this text is showing.|Mets la vidéo en pause quand ce texte est visible.|Metti in pausa il video quando si vede questo testo.|Pare o vídeo quando este texto estiver visível.
Arrastra los textos encima del vídeo y tira del punto para cambiar el tamaño. Se guardan solos.|Arrossega els textos sobre el vídeo i estira el punt per canviar-ne la mida. Es desen sols.|Drag the texts on the video and pull the dot to change their size. They save themselves.|Fais glisser les textes sur la vidéo et tire sur le point pour changer leur taille. Ils s'enregistrent tout seuls.|Trascina i testi sul video e tira il punto per cambiarne la dimensione. Si salvano da soli.|Arraste os textos sobre o vídeo e puxe o ponto para mudar o tamanho. Guardam-se sozinhos.
Signos de puntuación|Signes de puntuació|Punctuation|Ponctuation|Punteggiatura|Pontuação
Comas, puntos y comillas|Comes, punts i cometes|Commas, periods and quotes|Virgules, points et guillemets|Virgole, punti e virgolette|Vírgulas, pontos e aspas
Cómo entran los textos|Com entren els textos|How the texts appear|Comment les textes apparaissent|Come entrano i testi|Como entram os textos
Aquí no habla nadie, así que no hay frases que quitar.|Aquí no parla ningú, així que no hi ha frases per treure.|Nobody speaks here, so there are no sentences to remove.|Personne ne parle ici, il n'y a donc aucune phrase à enlever.|Qui non parla nessuno, quindi non ci sono frasi da togliere.|Aqui ninguém fala, por isso não há frases para tirar.
Apaga una frase y desaparece del vídeo, con su imagen y su sonido. Vuelve a encenderla cuando quieras.|Apaga una frase i desapareix del vídeo, amb la seva imatge i el seu so. Torna-la a encendre quan vulguis.|Turn a sentence off and it disappears from the video, picture and sound included. Turn it back on whenever you like.|Désactive une phrase et elle disparaît de la vidéo, avec son image et son son. Réactive-la quand tu veux.|Spegni una frase e sparisce dal video, con la sua immagine e il suo audio. Riaccendila quando vuoi.|Desligue uma frase e ela desaparece do vídeo, com a sua imagem e o seu som. Volte a ligá-la quando quiser.
Dejar esta frase|Deixar aquesta frase|Keep this sentence|Garder cette phrase|Tieni questa frase|Manter esta frase
En las respuestas puedes cambiar los vídeos, su orden, el ritmo y el idioma.|A les respostes pots canviar els vídeos, l'ordre, el ritme i l'idioma.|In the answers you can change the videos, their order, the pace and the language.|Dans les réponses, tu peux changer les vidéos, leur ordre, le rythme et la langue.|Nelle risposte puoi cambiare i video, il loro ordine, il ritmo e la lingua.|Nas respostas pode mudar os vídeos, a ordem, o ritmo e o idioma.
En las respuestas puedes cambiar el audio y el idioma.|A les respostes pots canviar l'àudio i l'idioma.|In the answers you can change the audio and the language.|Dans les réponses, tu peux changer l'audio et la langue.|Nelle risposte puoi cambiare l'audio e la lingua.|Nas respostas pode mudar o áudio e o idioma.
Golpe de zoom|Cop de zoom|Zoom punch|Coup de zoom|Colpo di zoom|Golpe de zoom
La cámara se acerca a partir de aquí|La càmera s'acosta a partir d'aquí|The camera moves in from here|La caméra se rapproche à partir d'ici|La camera si avvicina da qui in poi|A câmara aproxima-se a partir daqui
Efecto de sonido|Efecte de so|Sound effect|Effet sonore|Effetto sonoro|Efeito sonoro
Suena en este momento|Sona en aquest moment|Plays at this moment|Joué à ce moment|Suona in questo momento|Toca neste momento
Imagen|Imatge|Image|Image|Immagine|Imagem
Sale a partir de aquí|Surt a partir d'aquí|Shows from here|Apparaît à partir d'ici|Appare da qui in poi|Aparece a partir daqui
Una pantalla con tu color|Una pantalla amb el teu color|A screen in your color|Un écran à ta couleur|Una schermata con il tuo colore|Um ecrã com a sua cor
Al empezar el vídeo|En començar el vídeo|At the start of the video|Au début de la vidéo|All'inizio del video|No início do vídeo
Escribe aquí|Escriu aquí|Write here|Écris ici|Scrivi qui|Escreva aqui
Podcast automático|Podcast automàtic|Automatic podcast|Podcast automatique|Podcast automatico|Podcast automático
La app escucha el audio y busca sola una imagen de cada libro, persona o lugar que se nombra.|L'app escolta l'àudio i busca sola una imatge de cada llibre, persona o lloc que s'anomena.|The app listens to the audio and finds an image of every book, person or place mentioned, on its own.|L'app écoute l'audio et cherche toute seule une image de chaque livre, personne ou lieu cité.|L'app ascolta l'audio e cerca da sola un'immagine di ogni libro, persona o luogo nominato.|A app ouve o áudio e procura sozinha uma imagem de cada livro, pessoa ou lugar mencionado.
Busca una imagen de cada libro, persona o lugar que se nombra. Para eso manda esos nombres a Wikipedia y a Open Library; el audio no sale de tu ordenador.|Busca una imatge de cada llibre, persona o lloc que s'anomena. Per això envia aquests noms a la Viquipèdia i a Open Library; l'àudio no surt del teu ordinador.|Finds an image of every book, person or place mentioned. To do so it sends those names to Wikipedia and Open Library; the audio never leaves your computer.|Cherche une image de chaque livre, personne ou lieu cité. Pour cela, elle envoie ces noms à Wikipédia et à Open Library ; l'audio ne quitte pas ton ordinateur.|Cerca un'immagine di ogni libro, persona o luogo nominato. Per farlo invia quei nomi a Wikipedia e a Open Library; l'audio non esce dal tuo computer.|Procura uma imagem de cada livro, pessoa ou lugar mencionado. Para isso envia esses nomes à Wikipédia e à Open Library; o áudio não sai do seu computador.
Para encontrarlas, manda esos nombres a Wikipedia y a Open Library. El audio no sale de tu ordenador. Las portadas de libros tienen derechos de su editorial: decide tú si las usas.|Per trobar-les, envia aquests noms a la Viquipèdia i a Open Library. L'àudio no surt del teu ordinador. Les portades de llibres tenen drets de la seva editorial: decideix tu si les fas servir.|To find them, it sends those names to Wikipedia and Open Library. The audio never leaves your computer. Book covers belong to their publishers: it's up to you whether to use them.|Pour les trouver, elle envoie ces noms à Wikipédia et à Open Library. L'audio ne quitte pas ton ordinateur. Les couvertures de livres appartiennent à leurs éditeurs : à toi de décider si tu les utilises.|Per trovarle, invia quei nomi a Wikipedia e a Open Library. L'audio non esce dal tuo computer. Le copertine dei libri appartengono ai loro editori: decidi tu se usarle.|Para as encontrar, envia esses nomes à Wikipédia e à Open Library. O áudio não sai do seu computador. As capas dos livros têm direitos da editora: decida se as usa.
Empieza en cuanto subas el audio.|Comença tan bon punt pugis l'àudio.|It starts as soon as you upload the audio.|Ça commence dès que tu ajoutes l'audio.|Inizia appena carichi l'audio.|Começa assim que enviar o áudio.
Buscando imágenes, {0} %|Buscant imatges, {0} %|Finding images, {0}%|Recherche d'images, {0} %|Ricerca immagini, {0}%|A procurar imagens, {0} %
Buscando imágenes de lo que se nombra|Buscant imatges del que s'anomena|Finding images of what's mentioned|Recherche d'images de ce qui est cité|Ricerca delle immagini di ciò che viene nominato|A procurar imagens do que é mencionado
Buscar imágenes|Buscar imatges|Find images|Chercher des images|Cerca immagini|Procurar imagens
Buscar otra vez|Tornar a buscar|Search again|Chercher à nouveau|Cerca di nuovo|Procurar outra vez
No he podido buscar las imágenes. Mira que haya internet.|No he pogut buscar les imatges. Comprova que hi hagi internet.|I couldn't look for the images. Check your internet connection.|Je n'ai pas pu chercher les images. Vérifie ta connexion Internet.|Non sono riuscito a cercare le immagini. Controlla la connessione a internet.|Não consegui procurar as imagens. Verifique a ligação à internet.
Ya están. Quita las que no quieras.|Ja hi són. Treu les que no vulguis.|They're ready. Remove the ones you don't want.|Elles sont prêtes. Enlève celles que tu ne veux pas.|Sono pronte. Togli quelle che non vuoi.|Já estão. Tire as que não quiser.
No he encontrado imágenes para lo que se nombra.|No he trobat imatges per al que s'anomena.|I found no images for what's mentioned.|Je n'ai trouvé aucune image pour ce qui est cité.|Non ho trovato immagini per ciò che viene nominato.|Não encontrei imagens para o que é mencionado.
Ya están las imágenes. Apaga las que no quieras.|Ja hi ha les imatges. Apaga les que no vulguis.|The images are in. Turn off the ones you don't want.|Les images sont là. Désactive celles que tu ne veux pas.|Le immagini ci sono. Spegni quelle che non vuoi.|As imagens já estão. Desligue as que não quiser.
No he encontrado imágenes nuevas.|No he trobat imatges noves.|I found no new images.|Je n'ai trouvé aucune nouvelle image.|Non ho trovato nuove immagini.|Não encontrei imagens novas.
Tus imágenes|Les teves imatges|Your images|Tes images|Le tue immagini|As suas imagens
Pon tú las imágenes|Posa tu les imatges|Add the images yourself|Ajoute toi-même les images|Metti tu le immagini|Ponha você as imagens
Subir una imagen|Pujar una imatge|Upload an image|Ajouter une image|Carica un'immagine|Enviar uma imagem
Subir otra|Pujar-ne una altra|Upload another|En ajouter une autre|Caricane un'altra|Enviar outra
Cambiar la imagen|Canviar la imatge|Change the image|Changer l'image|Cambia l'immagine|Mudar a imagem
Imagen añadida.|Imatge afegida.|Image added.|Image ajoutée.|Immagine aggiunta.|Imagem adicionada.
Sube una imagen o pulsa «Buscar imágenes».|Puja una imatge o prem «Buscar imatges».|Upload an image or press “Find images”.|Ajoute une image ou appuie sur « Chercher des images ».|Carica un'immagine o premi «Cerca immagini».|Envie uma imagem ou carregue em «Procurar imagens».
Elige abajo qué imagen quieres.|Tria a sota quina imatge vols.|Choose below which image you want.|Choisis en dessous l'image que tu veux.|Scegli sotto quale immagine vuoi.|Escolha em baixo a imagem que quer.
Canción puesta.|Cançó posada.|Song added.|Morceau ajouté.|Canzone aggiunta.|Música adicionada.
Volver al editor|Tornar a l'editor|Back to the editor|Retour à l'éditeur|Torna all'editor|Voltar ao editor
Has cambiado los vídeos, el ritmo o el idioma: hay que cortar otra vez y se pierden los cambios hechos en el editor. ¿Seguir?|Has canviat els vídeos, el ritme o l'idioma: cal tornar a tallar i es perden els canvis fets a l'editor. Continuar?|You've changed the videos, the pace or the language: it has to be cut again and your editor changes will be lost. Continue?|Tu as changé les vidéos, le rythme ou la langue : il faut tout recouper et les changements faits dans l'éditeur seront perdus. Continuer ?|Hai cambiato i video, il ritmo o la lingua: bisogna tagliare di nuovo e si perdono le modifiche fatte nell'editor. Continuare?|Mudou os vídeos, o ritmo ou o idioma: é preciso cortar outra vez e perdem-se as alterações feitas no editor. Continuar?
Cortando y preparando el editor|Tallant i preparant l'editor|Cutting and preparing the editor|Découpe et préparation de l'éditeur|Taglio e preparazione dell'editor|A cortar e a preparar o editor
Haciendo tu vídeo|Fent el teu vídeo|Making your video|Création de ta vidéo|Creazione del tuo video|A fazer o seu vídeo
Ver los anteriores|Veure els anteriors|See the previous ones|Voir les précédents|Vedi i precedenti|Ver os anteriores
Ver los siguientes|Veure els següents|See the next ones|Voir les suivants|Vedi i successivi|Ver os seguintes
Descargando tu vídeo. En «Más» tienes los autores para pegar en la descripción.|Descarregant el teu vídeo. A «Més» tens els autors per enganxar a la descripció.|Downloading your video. Under “More” you'll find the credits to paste in the description.|Téléchargement de ta vidéo. Dans « Plus », tu trouveras les crédits à coller dans la description.|Download del tuo video. In «Altro» trovi gli autori da incollare nella descrizione.|A transferir o seu vídeo. Em «Mais» tem os autores para colar na descrição.
Este vídeo aún no está montado.|Aquest vídeo encara no està muntat.|This video hasn't been edited yet.|Cette vidéo n'est pas encore montée.|Questo video non è ancora montato.|Este vídeo ainda não está montado.
No he podido guardar el último cambio. Deshazlo y prueba otra vez.|No he pogut desar l'últim canvi. Desfés-lo i torna-ho a provar.|I couldn't save the last change. Undo it and try again.|Je n'ai pas pu enregistrer le dernier changement. Annule-le et réessaie.|Non sono riuscito a salvare l'ultima modifica. Annullala e riprova.|Não consegui guardar a última alteração. Desfaça-a e tente outra vez.
No queda nada que montar.|No queda res per muntar.|There's nothing left to edit.|Il ne reste rien à monter.|Non resta niente da montare.|Não resta nada para montar.
Este proyecto está abierto en otra pestaña. Ciérrala y prueba otra vez.|Aquest projecte està obert en una altra pestanya. Tanca-la i torna-ho a provar.|This project is open in another tab. Close it and try again.|Ce projet est ouvert dans un autre onglet. Ferme-le et réessaie.|Questo progetto è aperto in un'altra scheda. Chiudila e riprova.|Este projeto está aberto noutro separador. Feche-o e tente outra vez.
Activa Montalia|Activa Montalia|Activate Montalia|Active Montalia|Attiva Montalia|Ative o Montalia
Hace falta una clave. Vale solo para este ordenador y se pone una vez.|Cal una clau. Només val per a aquest ordinador i es posa una vegada.|You need a key. It only works on this computer and you enter it once.|Il faut une clé. Elle ne marche que sur cet ordinateur et se saisit une seule fois.|Serve una chiave. Vale solo per questo computer e si inserisce una volta.|É preciso uma chave. Só vale para este computador e põe-se uma vez.
1. Envía este código a quien te ha pasado Montalia|1. Envia aquest codi a qui t'ha passat Montalia|1. Send this code to the person who gave you Montalia|1. Envoie ce code à la personne qui t'a donné Montalia|1. Invia questo codice a chi ti ha dato Montalia|1. Envie este código a quem lhe passou o Montalia
Copiar el código|Copiar el codi|Copy the code|Copier le code|Copia il codice|Copiar o código
Copiado|Copiat|Copied|Copié|Copiato|Copiado
Cópialo tú: ya está seleccionado|Copia'l tu: ja està seleccionat|Copy it yourself: it's already selected|Copie-le toi-même : il est déjà sélectionné|Copialo tu: è già selezionato|Copie-o você: já está selecionado
2. Pega aquí la clave que te envíe|2. Enganxa aquí la clau que t'enviï|2. Paste the key they send you here|2. Colle ici la clé reçue|2. Incolla qui la chiave che ricevi|2. Cole aqui a chave que receber
Activar|Activar|Activate|Activer|Attiva|Ativar
Pega primero la clave.|Enganxa primer la clau.|Paste the key first.|Colle d'abord la clé.|Incolla prima la chiave.|Cole primeiro a chave.
Esa clave no es de este ordenador, o falta un trozo. Cópiala entera.|Aquesta clau no és d'aquest ordinador, o en falta un tros. Copia-la sencera.|That key isn't for this computer, or part of it is missing. Copy all of it.|Cette clé n'est pas pour cet ordinateur, ou il en manque un morceau. Copie-la en entier.|Questa chiave non è di questo computer, o ne manca un pezzo. Copiala tutta.|Essa chave não é deste computador ou falta um pedaço. Copie-a inteira.
Falta la clave de Montalia.|Falta la clau de Montalia.|The Montalia key is missing.|Il manque la clé de Montalia.|Manca la chiave di Montalia.|Falta a chave do Montalia.
No puedo leer el código|No puc llegir el codi|I can't read the code|Je ne peux pas lire le code|Non riesco a leggere il codice|Não consigo ler o código
No conecto con la app. Mira que siga abierta.|No connecto amb l'app. Mira que segueixi oberta.|I can't reach the app. Check it's still open.|Je n'arrive pas à joindre l'app. Vérifie qu'elle est ouverte.|Non riesco a contattare l'app. Controlla che sia aperta.|Não consigo ligar à app. Veja se continua aberta.
`.trim().split('\n').map(l => { const [k, ...v] = l.split('|'); return [k, v]; }));
