#ifndef VARCHAR_H
#define VARCHAR_H

#include <stddef.h>

/**
 * Structure représentant une chaine de caractères de longueur variable.
 */
typedef struct {
    char *txt;          // Tableau dynamique de caractères, termine par '\0'
    size_t max_size;    // Taille maximale de la chaine
    size_t size;        // Taille effective de la chaine
} varchar_t;

/**
 * Création de la chaine étant donnée sa taille maximale.
 * La chaine est initialisée à l’état vide (size=0).
 */
varchar_t create_varchar(size_t max_size);

/**
 * Lit une chaine à partir du clavier et place dans la variable.
 * Lit jusqu'à max_size ou '\n'.
 */
void scan_varchar(varchar_t *ptr_varchar);

/**
 * Retourne la position (index) de la n-ème occurrence de word dans la chaine.
 * Retourne -1 si le mot n’est pas trouvé.
 */
int find_word(const varchar_t *const ptr_varchar, const char *word, int n);

/**
 * Remplace la n-ème occurrence de word1 par word2.
 * Si le remplacement dépasse max_size, il est tronqué.
 */
void replace_word(varchar_t *const ptr_varchar, const char *word1, const char *word2, int n);

/**
 * Calcule et retourne la liste des caractères et leurs fréquences.
 * Retourne un tableau statique de 256 entiers où l'index est le code ASCII.
 */
int* count_char(const varchar_t *const ptr_varchar);

/**
 * Enregistre une chaine varchar_t dans un fichier texte.
 */
void save_varchar(const varchar_t *const ptr_varchar, const char *filename);

/**
 * Charge le contenu d'un fichier texte dans une variable varchar_t.
 */
void load_varchar(varchar_t *ptr_varchar, const char *filename);

/**
 * Libère la mémoire allouée pour la chaine.
 */
void free_varchar(varchar_t *ptr_varchar);

#endif
