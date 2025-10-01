import pyxel
from math import sqrt
from random import randint, uniform

class Jeu:
    class Cbulle:
        def __init__(self):
            self.xc = randint(50, 1870)
            self.yc = randint(50, 1030)
            self.rayon = randint(5, 15)
            self.dirx = uniform(-2, 2)
            self.diry = uniform(-2, 2)
            self.compteur_direction = 0
            self.duree_direction = randint(60, 120)  # 1-2 secondes à 60 FPS
            self.couleur = randint(1, 15)
            self.a_mange = False  # Flag pour savoir si la bulle vient de manger
            
        def Cdeplacement(self, petites_bulles, autres_bulles, joueur):
            # Vérifier que la bulle est valide
            if not hasattr(self, 'xc') or not hasattr(self, 'yc') or not hasattr(self, 'rayon'):
                return
            
            # Si la bulle vient de manger, s'assurer qu'elle continue de bouger
            if hasattr(self, 'a_mange') and self.a_mange:
                self.a_mange = False
                # S'assurer que la bulle a une direction valide
                if not hasattr(self, 'dirx') or abs(self.dirx) < 0.5:
                    self.dirx = uniform(-2, 2)
                if not hasattr(self, 'diry') or abs(self.diry) < 0.5:
                    self.diry = uniform(-2, 2)
                # Réinitialiser le compteur pour chercher une nouvelle cible immédiatement
                self.compteur_direction = self.duree_direction
                
            self.compteur_direction += 1
            
            # IA : Chercher des cibles à manger (toujours chercher)
            meilleure_cible = None
            meilleure_distance = float('inf')
            
            # Chercher des petites bulles immobiles (nourriture facile)
            petites_bulles_valides = [b for b in petites_bulles if b is not None]
            for petite_bulle in petites_bulles_valides:
                if hasattr(petite_bulle, 'xc') and hasattr(petite_bulle, 'yc'):
                    try:
                        distance = sqrt((petite_bulle.xc - self.xc)**2 + (petite_bulle.yc - self.yc)**2)
                        if distance < 300 and distance < meilleure_distance and distance > 0:  # Portée de vision
                            meilleure_cible = petite_bulle
                            meilleure_distance = distance
                    except:
                        continue
            
            # Chercher d'autres bulles mobiles plus petites (compétition)
            for autre_bulle in autres_bulles:
                if (autre_bulle is not None and autre_bulle != self and 
                    hasattr(autre_bulle, 'rayon') and hasattr(autre_bulle, 'xc') and
                    hasattr(autre_bulle, 'yc') and autre_bulle.rayon < self.rayon):
                    try:
                        distance = sqrt((autre_bulle.xc - self.xc)**2 + (autre_bulle.yc - self.yc)**2)
                        if distance < 250 and distance < meilleure_distance and distance > 0:
                            meilleure_cible = autre_bulle
                            meilleure_distance = distance
                    except:
                        continue
            
            # Chercher le joueur s'il est plus petit (danger mais opportunité)
            if joueur is not None and hasattr(joueur, 'taille') and joueur.taille < self.rayon:
                distance = sqrt((joueur.px - self.xc)**2 + (joueur.py - self.yc)**2)
                if distance < 200 and distance < meilleure_distance and distance > 0:
                    meilleure_cible = joueur
                    meilleure_distance = distance
            
            # Se diriger vers la meilleure cible
            if meilleure_cible is not None and meilleure_distance > 0:
                try:
                    # Vérifier que la cible existe toujours
                    cible_valide = False
                    if hasattr(meilleure_cible, 'xc'):  # Bulle
                        # Vérifier si la cible est toujours dans la liste
                        if meilleure_cible in petites_bulles_valides or meilleure_cible in autres_bulles:
                            direction_x = (meilleure_cible.xc - self.xc) / meilleure_distance
                            direction_y = (meilleure_cible.yc - self.yc) / meilleure_distance
                            cible_valide = True
                    else:  # Joueur
                        direction_x = (meilleure_cible.px - self.xc) / meilleure_distance
                        direction_y = (meilleure_cible.py - self.yc) / meilleure_distance
                        cible_valide = True
                    
                    if cible_valide:
                        # Vitesse d'approche (plus rapide vers les cibles)
                        vitesse_approche = 1.5
                        # Mise à jour de la direction pour la persistance du mouvement
                        self.dirx = direction_x * vitesse_approche
                        self.diry = direction_y * vitesse_approche
                        self.xc += self.dirx
                        self.yc += self.diry
                    else:
                        # Cible invalide, forcer une nouvelle recherche
                        self.compteur_direction = self.duree_direction
                        # Donner une direction aléatoire temporaire
                        if not hasattr(self, 'dirx') or abs(self.dirx) < 0.5:
                            self.dirx = uniform(-2, 2)
                        if not hasattr(self, 'diry') or abs(self.diry) < 0.5:
                            self.diry = uniform(-2, 2)
                        self.xc += self.dirx
                        self.yc += self.diry
                except:
                    # Si erreur, passer en mouvement aléatoire
                    self.compteur_direction = self.duree_direction
                    if not hasattr(self, 'dirx') or abs(self.dirx) < 0.5:
                        self.dirx = uniform(-2, 2)
                    if not hasattr(self, 'diry') or abs(self.diry) < 0.5:
                        self.diry = uniform(-2, 2)
                    self.xc += self.dirx
                    self.yc += self.diry
            else:
                # Mouvement aléatoire stable si pas de cible
                if self.compteur_direction >= self.duree_direction:
                    self.dirx = uniform(-2, 2)
                    self.diry = uniform(-2, 2)
                    self.compteur_direction = 0
                    self.duree_direction = randint(60, 120)
                
                # S'assurer que la bulle a toujours une direction valide
                if not hasattr(self, 'dirx') or abs(self.dirx) < 0.1:
                    self.dirx = uniform(-2, 2)
                if not hasattr(self, 'diry') or abs(self.diry) < 0.1:
                    self.diry = uniform(-2, 2)
                    
                self.xc += self.dirx
                self.yc += self.diry
                    
            # Passage de l'autre côté de la fenêtre (effet pacman)
            if self.xc < -self.rayon:
                self.xc = 1920 + self.rayon
            elif self.xc > 1920 + self.rayon:
                self.xc = -self.rayon
                
            if self.yc < -self.rayon:
                self.yc = 1080 + self.rayon
            elif self.yc > 1080 + self.rayon:
                self.yc = -self.rayon
    
    class PetiteBulle:
        def __init__(self):
            self.xc = randint(20, 1900)
            self.yc = randint(20, 1060)
            self.rayon = randint(2, 4)  # Très petites
            self.couleur = randint(1, 15)

    def __init__(self):
        # Création de la fenêtre de jeu
        pyxel.init(1920, 1080, title="Agario")
        
        # Création du joueur au centre
        self.px, self.py = 960, 540
        self.taille = 10
        self.vitesse = 3
        
        # Création de 15 bulles avec des paramètres aléatoires
        self.bulles = []
        for i in range(15):
            self.bulles.append(self.Cbulle())

        # Création de 30 petites bulles immobiles
        self.petites_bulles = []
        for i in range(30):
            self.petites_bulles.append(self.PetiteBulle())

        # Variables de jeu
        self.score = 0
        self.game_over = False
        
        # Variables pour l'apparition de nouvelles bulles
        self.prochaine_bulle = randint(30, 60)  # 0.5-1 seconde à 60 FPS
        self.compteur_bulles = 0

        pyxel.run(self.update, self.draw)

    def Pdeplacement(self):
        if self.game_over:
            return
            
        # Déplacement du joueur avec les flèches
        if pyxel.btn(pyxel.KEY_RIGHT):
            self.px += self.vitesse
        if pyxel.btn(pyxel.KEY_LEFT):
            self.px -= self.vitesse
        if pyxel.btn(pyxel.KEY_DOWN):
            self.py += self.vitesse
        if pyxel.btn(pyxel.KEY_UP):
            self.py -= self.vitesse
            
        # Passage de l'autre côté de la fenêtre (effet pacman) pour le joueur
        if self.px < -self.taille:
            self.px = 1920 + self.taille
        elif self.px > 1920 + self.taille:
            self.px = -self.taille
            
        if self.py < -self.taille:
            self.py = 1080 + self.taille
        elif self.py > 1080 + self.taille:
            self.py = -self.taille
            
        # Réduction de taille au fil du temps (plus lente)
        if pyxel.frame_count % 300 == 0 and self.taille > 5:
            self.taille -= 0.5

    def Collision(self):
        if pyxel.frame_count <= 10:
            return
            
        # Collisions entre bulles (limiter pour éviter les problèmes de performance)
        bulles_actives = [b for b in self.bulles if b is not None][:20]  # Max 20 bulles pour les collisions
        bulles_a_supprimer = []
        
        for i in range(len(bulles_actives)):
            for j in range(i + 1, len(bulles_actives)):
                try:
                    # Calcul de la distance entre les centres
                    distance = sqrt((bulles_actives[i].xc - bulles_actives[j].xc)**2 + 
                                  (bulles_actives[i].yc - bulles_actives[j].yc)**2)
                    
                    if distance <= bulles_actives[i].rayon + bulles_actives[j].rayon:
                        # La plus grande absorbe la plus petite
                        if bulles_actives[i].rayon >= bulles_actives[j].rayon:
                            # Augmenter la taille
                            bulles_actives[i].rayon += bulles_actives[j].rayon * 0.5
                            # Marquer que la bulle a mangé
                            if hasattr(bulles_actives[i], 'a_mange'):
                                bulles_actives[i].a_mange = True
                            # Conserver le mouvement actuel
                            if hasattr(bulles_actives[j], 'dirx') and hasattr(bulles_actives[j], 'diry'):
                                # Combiner les directions pour un mouvement fluide
                                bulles_actives[i].dirx = (bulles_actives[i].dirx + bulles_actives[j].dirx * 0.3) * 0.8
                                bulles_actives[i].diry = (bulles_actives[i].diry + bulles_actives[j].diry * 0.3) * 0.8
                            bulles_a_supprimer.append(bulles_actives[j])
                        else:
                            # Augmenter la taille
                            bulles_actives[j].rayon += bulles_actives[i].rayon * 0.5
                            # Marquer que la bulle a mangé
                            if hasattr(bulles_actives[j], 'a_mange'):
                                bulles_actives[j].a_mange = True
                            # Conserver le mouvement actuel
                            if hasattr(bulles_actives[i], 'dirx') and hasattr(bulles_actives[i], 'diry'):
                                # Combiner les directions pour un mouvement fluide
                                bulles_actives[j].dirx = (bulles_actives[j].dirx + bulles_actives[i].dirx * 0.3) * 0.8
                                bulles_actives[j].diry = (bulles_actives[j].diry + bulles_actives[i].diry * 0.3) * 0.8
                            bulles_a_supprimer.append(bulles_actives[i])
                except:
                    # Ignorer les erreurs pour éviter les crashes
                    pass
        
        # Supprimer les bulles mangées
        for bulle_a_supprimer in bulles_a_supprimer:
            for k, bulle in enumerate(self.bulles):
                if bulle == bulle_a_supprimer:
                    self.bulles[k] = None
                    break

    def CollisionBullesPetites(self):
        """Gère les collisions entre bulles mobiles et petites bulles immobiles"""
        if pyxel.frame_count <= 10:
            return
            
        for i in range(len(self.bulles)):
            if self.bulles[i] is None:
                continue
                
            for j in range(len(self.petites_bulles)):
                if self.petites_bulles[j] is None:
                    continue
                    
                try:
                    # Calcul de la distance
                    distance = sqrt((self.bulles[i].xc - self.petites_bulles[j].xc)**2 + 
                                  (self.bulles[i].yc - self.petites_bulles[j].yc)**2)
                    
                    if distance <= self.bulles[i].rayon + self.petites_bulles[j].rayon:
                        # La bulle mobile mange la petite bulle
                        self.bulles[i].rayon += self.petites_bulles[j].rayon * 0.3
                        # Marquer que la bulle a mangé pour forcer la recherche d'une nouvelle cible
                        if hasattr(self.bulles[i], 'a_mange'):
                            self.bulles[i].a_mange = True
                        self.petites_bulles[j] = None
                except:
                    pass
    
    def Pcollision(self):
        if pyxel.frame_count <= 10 or self.game_over:
            return
            
        # Collisions entre joueur et bulles mobiles
        for i in range(len(self.bulles)):
            if self.bulles[i] is None:
                continue
                
            # Calcul de la distance entre le joueur et la bulle
            distance = sqrt((self.bulles[i].xc - self.px)**2 + 
                          (self.bulles[i].yc - self.py)**2)
            
            if distance <= self.bulles[i].rayon + self.taille:
                if self.bulles[i].rayon > self.taille:
                    # Le joueur meurt
                    self.game_over = True
                    print(f"Game Over! Score: {self.score}")
                elif self.bulles[i].rayon < self.taille:
                    # Le joueur absorbe la bulle
                    self.taille += self.bulles[i].rayon * 0.5
                    self.score += 1
                    # Marquer la bulle pour forcer une mise à jour des autres bulles
                    if hasattr(self.bulles[i], 'a_mange'):
                        self.bulles[i].a_mange = True
                    self.bulles[i] = None
                    print(f"Score: {self.score}")
        
        # Collisions entre joueur et petites bulles immobiles
        for i in range(len(self.petites_bulles)):
            if self.petites_bulles[i] is None:
                continue
                
            # Calcul de la distance entre le joueur et la petite bulle
            distance = sqrt((self.petites_bulles[i].xc - self.px)**2 + 
                          (self.petites_bulles[i].yc - self.py)**2)
            
            if distance <= self.petites_bulles[i].rayon + self.taille:
                # Le joueur absorbe toujours les petites bulles
                self.taille += self.petites_bulles[i].rayon * 0.3
                self.score += 1
                self.petites_bulles[i] = None
                print(f"Petite bulle mangée! Score: {self.score}")

    def nettoyer_bulles(self):
        """Supprime les bulles absorbées de la liste"""
        # Nettoyer les bulles mobiles
        nouvelles_bulles = []
        for bulle in self.bulles:
            if bulle is not None:
                # Vérifier que la bulle a des coordonnées valides
                if (0 <= bulle.xc <= 1920 and 0 <= bulle.yc <= 1080 and 
                    bulle.rayon > 0 and bulle.rayon < 100):
                    nouvelles_bulles.append(bulle)
        self.bulles = nouvelles_bulles
        
        # Nettoyer les petites bulles
        self.petites_bulles = [bulle for bulle in self.petites_bulles if bulle is not None]

    def deplacer_bulles(self):
        """Déplace toutes les bulles actives"""
        # Limiter le nombre de bulles à traiter pour éviter les problèmes de performance
        bulles_actives = [b for b in self.bulles if b is not None][:30]  # Max 30 bulles actives
        for bulle in bulles_actives:
            try:
                bulle.Cdeplacement(self.petites_bulles, self.bulles, self)
            except:
                # Ignorer les erreurs pour éviter les crashes
                pass
    
    def ajouter_nouvelle_bulle(self):
        """Ajoute une nouvelle bulle mobile à intervalles irréguliers"""
        self.compteur_bulles += 1
        if self.compteur_bulles >= self.prochaine_bulle:
            # Limiter le nombre maximum de bulles mobiles pour éviter les problèmes de performance
            if len([b for b in self.bulles if b is not None]) < 50:
                self.bulles.append(self.Cbulle())
            self.compteur_bulles = 0
            self.prochaine_bulle = randint(30, 60)  # 0.5-1 seconde à 60 FPS
    
    def ajouter_nouvelle_petite_bulle(self):
        """Ajoute une nouvelle petite bulle immobile de temps en temps"""
        if len(self.petites_bulles) < 60:  # Maintenir un minimum de petites bulles
            self.petites_bulles.append(self.PetiteBulle())

    def draw(self):
        pyxel.cls(0)  # Fond noir
        
        # Affichage des petites bulles immobiles (en premier pour être en arrière-plan)
        for petite_bulle in self.petites_bulles:
            if petite_bulle is not None:
                pyxel.circ(petite_bulle.xc, petite_bulle.yc, petite_bulle.rayon, petite_bulle.couleur)
        
        # Affichage des bulles mobiles
        for bulle in self.bulles:
            if bulle is not None:
                pyxel.circ(bulle.xc, bulle.yc, bulle.rayon, bulle.couleur)
        
        # Affichage du joueur (en dernier pour être au premier plan)
        if not self.game_over:
            pyxel.circ(self.px, self.py, self.taille, 7)  # Bleu
        else:
            pyxel.circ(self.px, self.py, self.taille, 8)  # Rouge quand mort
        
        # Affichage du score
        pyxel.text(10, 10, f"Score: {self.score}", 7)
        pyxel.text(10, 20, f"Taille: {self.taille:.1f}", 7)
        pyxel.text(10, 30, f"Bulles mobiles: {len([b for b in self.bulles if b is not None])}", 7)
        pyxel.text(10, 40, f"Petites bulles: {len([b for b in self.petites_bulles if b is not None])}", 7)
        
        # Instructions
        pyxel.text(10, 1050, "Fleches: Deplacement | Y: Grandir | P: Ajouter bulle | ECHAP: Quitter", 6)
        
        if self.game_over:
            pyxel.text(800, 500, "GAME OVER", 8)
            pyxel.text(750, 520, "Appuyez sur R pour recommencer", 7)

    def update(self):
        if not self.game_over:
            self.Pdeplacement()
            self.Collision()  # Collisions entre bulles mobiles
            self.CollisionBullesPetites()  # Collisions bulles/petites bulles
            self.Pcollision()  # Collisions avec le joueur
            self.nettoyer_bulles()  # Nettoyage immédiat après toutes les collisions
            self.deplacer_bulles()  # Déplacement après nettoyage
            self.ajouter_nouvelle_bulle()
            
            # Ajouter de nouvelles petites bulles de temps en temps
            if pyxel.frame_count % 30 == 0:  # Toutes les 0.5 secondes
                self.ajouter_nouvelle_petite_bulle()
        
        # Contrôles
        if pyxel.btn(pyxel.KEY_ESCAPE):
            pyxel.quit()

        if pyxel.btn(pyxel.KEY_Y) and not self.game_over:
            self.taille += 2

        if pyxel.btn(pyxel.KEY_P) and not self.game_over:
            self.bulles.append(self.Cbulle())

        # Redémarrage du jeu
        if pyxel.btn(pyxel.KEY_R) and self.game_over:
            self.__init__()

# Lancement du jeu
Jeu()