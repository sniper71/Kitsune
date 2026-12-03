## Modèle : hameçonnage / domaine malveillant

- [ ] Verser le message reçu (.eml) aux preuves et l'analyser : `enquete scan eml message.eml`
- [ ] Ne JAMAIS ouvrir les pièces jointes : version sûre avec `enquete securiser`
- [ ] Domaine : enregistrement récent ? registrar, hébergeur, certificats (`enquete scan domaine`)
- [ ] Domaines sosies de la marque visée (dnstwist, inclus dans le scan de domaine)
- [ ] Infrastructure partagée : même IP, même certificat, même identifiant analytics
- [ ] Captures du site AVANT sa disparition (`enquete capture URL --ecran --archiver`), archive WARC incluse
- [ ] Adresses de paiement éventuelles (crypto) : `enquete scan crypto ADRESSE`
- [ ] Signalement : hébergeur, registrar, PHAROS / signal-spam, la marque usurpée
