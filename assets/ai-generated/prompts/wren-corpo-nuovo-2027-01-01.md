# Wren senza vestiti: viste e base 3D (1/1/2027)

Corpo di Wren rifatto da zero, con i soli pantaloncini aderenti, alto 1,80 m (D-080). Direzione scelta da Valerio il 1/1/2027 (D-113). File in `/mnt/project-files/wren/corpo-nuovo/`. I testi completi dei prompt restano nei job di Higgsfield indicati qui; sotto c'è che cosa chiedeva ciascuno.

Spesa: 26 crediti per le otto viste, 5,25 per correggere le mani, 18 per Tripo. Totale 49,25.

## Viste

Modello `gpt_image_2_6`, 4K, qualità alta, 3,25 crediti l'una. A = braccia aperte, T = braccia a 90 gradi dal busto.

| Vista | Job | Formato | Riferimenti | Esito |
| --- | --- | --- | --- | --- |
| A fronte | `ea42136e-c882-4778-b3b5-49c046769425` | 4:5 | tavola del corpo `e2949b9c-4140-4c45-8196-df695bbed2be` | Approvata da Valerio |
| T fronte | `625191bb-3a1d-4426-8d86-2c4be45bfa91` | 1:1 | A fronte | Approvata da Valerio |
| A sinistra | `e7780039-b428-4ab9-9855-1823c3e554d6` | 4:5 | nel job | Mano corretta dopo |
| A retro | `6ced0caf-3d91-4428-b614-e49af2385230` | 4:5 | nel job | Mani sbagliate, sostituita |
| A destra | `d390e6b2-95dc-44d8-81ec-c38533797058` | 4:5 | nel job | Sostituita dalla sinistra specchiata |
| T sinistra | `2759c000-d9c9-4a2e-92df-ef1488732e07` | 1:1 | A sinistra, T fronte | Scartata: vita 39 mm più bassa e cosce 35 mm più grosse |
| T retro | `c49c1dcb-f6e6-4f75-a4e5-7c3b0b053d61` | 1:1 | nel job | Tenuta |
| T destra | `27ce14f3-7aec-4040-a37a-af678cd205be` | 4:5 | A destra, T sinistra | Tenuta; specchiata fa da T sinistra |

Il primo tentativo di A fronte (`0229aff8-9e89-4980-944c-5d2ac51a16b7`) è stato fermato dal filtro di sicurezza e non addebitato. È passato con pantaloncini sportivi a metà coscia e le parole "adult male athlete" e "athletic compression shorts".

## Correzione delle mani

| Che cosa | Job | Parametri | Riferimenti |
| --- | --- | --- | --- |
| A retro: palmi verso la camera, pollice dalla parte del corpo | `21dc575f-0a1a-4742-8b32-5c002643c594` | 4:5, 4K, 3,25 crediti | A retro, A fronte |
| Mani dei due lati, ruotate di circa 45 gradi | `825cb774-b4df-4319-86c3-45414f2141b0` | 16:9, 2K, 2 crediti | due ritagli dei lati affiancati, A fronte |

La mano sinistra corretta è stata innestata nella vista A sinistra con un bordo sfumato e il colore riportato a quello di prima. La vista A destra è la sinistra specchiata.

## Base 3D

Job `2324740e-708c-4ec8-9177-246467835d15`, `tripo_h3_1_multiview_to_3d`, 18 crediti. Parametri: `{"pbr": true, "texture_quality": "detailed", "geometry_quality": "detailed"}`. Viste A nell'ordine fronte, sinistra, retro, destra. File: `corpo-nudo-tripo-h3.1.glb`, 1.998.416 triangoli, una sola superficie chiusa.

[Confronto fra viste e modello](../../../production/qa/evidence/wren-corpo-nuovo/viste-e-modello.jpg). Il modello è più pieno delle viste di circa 10-25 mm sulle larghezze e sulle profondità. Vene e muscoli sono più marcati delle viste.
