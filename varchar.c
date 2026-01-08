#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "varchar.h"

varchar_t create_varchar(size_t max_size) {
    varchar_t v;
    v.max_size = max_size;
    v.size = 0;
    v.txt = (char *)malloc((max_size + 1) * sizeof(char));
    if (v.txt) {
        v.txt[0] = '\0';
    }
    return v;
}

void scan_varchar(varchar_t *ptr_varchar) {
    if (!ptr_varchar || !ptr_varchar->txt) return;

    int c;
    size_t i = 0;
    
    // Vider le buffer d'entrée si nécessaire (optionnel mais prudent)
    // Ici on suppose qu'on lit direct
    
    // Lire caractère par caractère
    while (i < ptr_varchar->max_size) {
        c = getchar();
        if (c == '\n' || c == EOF) {
            break;
        }
        ptr_varchar->txt[i] = (char)c;
        i++;
    }
    
    ptr_varchar->txt[i] = '\0';
    ptr_varchar->size = i;

    // Si on a arrêté a cause de max_size mais qu'il reste des chars jusqu'au \n
    if (i == ptr_varchar->max_size && c != '\n' && c != EOF) {
        while ((c = getchar()) != '\n' && c != EOF); // Consommer le reste de la ligne
    }
}

int find_word(const varchar_t *const ptr_varchar, const char *word, int n) {
    if (!ptr_varchar || !ptr_varchar->txt || !word || n <= 0) return -1;

    const char *p = ptr_varchar->txt;
    int count = 0;
    
    while ((p = strstr(p, word)) != NULL) {
        count++;
        if (count == n) {
            return (int)(p - ptr_varchar->txt);
        }
        p++; // Avancer pour trouver la prochaine occurrence (chevauchement possible? strstr standard: non implicite, mais avancé de 1 permet tout)
             // Pour éviter le chevauchement, on ferait p += strlen(word);
             // Le sujet ne précise pas, comportement standard avance de 1.
    }
    
    return -1;
}

void replace_word(varchar_t *const ptr_varchar, const char *word1, const char *word2, int n) {
    if (!ptr_varchar || !ptr_varchar->txt || !word1 || !word2) return;

    int pos_index = find_word(ptr_varchar, word1, n);
    if (pos_index == -1) return; // Pas trouvé

    size_t len1 = strlen(word1);
    size_t len2 = strlen(word2);
    size_t current_len = ptr_varchar->size;

    // Calcul de la nouvelle taille théorique
    // Taille finale = actuelle - len1 + len2
    // Risque de dépassement
    
    long diff = (long)len2 - (long)len1;
    
    if (current_len + diff > ptr_varchar->max_size) {
        // Cas ou ça dépasse : on tronque ou on annule ?
        // On va essayer de faire rentrer ce qui peut rentrer.
        // Mais remplacer un mot au milieu et tronquer la fin est complexe.
        // Simplification : si ça dépasse, on ne remplace pas ou on warning.
        printf("Erreur: Le remplacement depasse la taille maximale (%zu > %zu)\n", current_len + diff, ptr_varchar->max_size);
        return; 
    }

    char *pos_ptr = ptr_varchar->txt + pos_index;
    
    if (len2 != len1) {
        // Déplacer la suite de la chaine
        // memmove gère le chevauchement
        // on déplace (txt + pos + len1) vers (txt + pos + len2)
        // La taille à déplacer est (current_len - (pos_index + len1) + 1 (pour \0))
        memmove(pos_ptr + len2, pos_ptr + len1, current_len - (pos_index + len1) + 1);
    }

    // Copier le mot 2
    memcpy(pos_ptr, word2, len2);
    
    // Mettre à jour la taille
    ptr_varchar->size += diff;
}

int* count_char(const varchar_t *const ptr_varchar) {
    static int freqs[256]; // Variable statique pour retourner un pointeur valide
    // Attention: non thread-safe, mais ok pour cet exo simple
    
    for (int i = 0; i < 256; i++) freqs[i] = 0;

    if (!ptr_varchar || !ptr_varchar->txt) return freqs;

    for (size_t i = 0; i < ptr_varchar->size; i++) {
        unsigned char c = (unsigned char)ptr_varchar->txt[i];
        freqs[c]++;
    }
    return freqs;
}

void save_varchar(const varchar_t *const ptr_varchar, const char *filename) {
    if (!ptr_varchar || !ptr_varchar->txt || !filename) return;
    FILE *f = fopen(filename, "w");
    if (f) {
        fprintf(f, "%s", ptr_varchar->txt);
        fclose(f);
    } else {
        perror("Erreur sauvegarde");
    }
}

void load_varchar(varchar_t *ptr_varchar, const char *filename) {
    if (!ptr_varchar || !filename) return;
    
    FILE *f = fopen(filename, "r");
    if (!f) {
        perror("Erreur chargement");
        return;
    }

    // On lit tout le fichier ou jusqu'à max_size
    // On réinitialise size
    ptr_varchar->size = 0;
    int c;
    size_t i = 0;
    while (i < ptr_varchar->max_size && (c = fgetc(f)) != EOF) {
        ptr_varchar->txt[i] = (char)c;
        i++;
    }
    ptr_varchar->txt[i] = '\0';
    ptr_varchar->size = i;
    
    fclose(f);
}

void free_varchar(varchar_t *ptr_varchar) {
    if (ptr_varchar && ptr_varchar->txt) {
        free(ptr_varchar->txt);
        ptr_varchar->txt = NULL;
        ptr_varchar->size = 0;
        ptr_varchar->max_size = 0;
    }
}
