#include <stdio.h>
#include <stdlib.h>
#include "varchar.h"

void print_separator() {
    printf("\n------------------------------------------------\n");
}

int main() {
    printf("=== Test des operations sur varchar_t ===\n");

    // 1. Creation
    printf("\n[1] Creation d'une chaine (max_size=100)...\n");
    varchar_t v = create_varchar(100);
    printf("Chaine creee. Size: %zu, Max: %zu, Content: '%s'\n", v.size, v.max_size, v.txt);

    // 2. Scan
    printf("\n[2] Scan: Veuillez entrer une phrase suivie de Entree : ");
    // scan_varchar(&v); 
    // Pour automatiser le test sans input utilisateur bloquant, je vais simuler un input ou je demande a l'utilisateur de taper s'il le souhaite.
    // Mais pour un test automatique, c'est mieux si je pré-remplis, ou je laisse scan_varchar lire stdin.
    // Pour ce code, je vais le laisser lire stdin.
    scan_varchar(&v);
    printf("Chaine lue : '%s' (taille: %zu)\n", v.txt, v.size);

    // 3. Find word
    char word[50];
    printf("\n[3] Recherche : Entrez un mot a chercher : ");
    scanf("%s", word);
    int n = 1;
    printf("Position de la 1ere occurrence de '%s' : %d\n", word, find_word(&v, word, n));
    
    // 4. Replace word
    char old_w[50], new_w[50];
    printf("\n[4] Remplacement :\n");
    printf("Mot a remplacer : ");
    scanf("%s", old_w);
    printf("Nouveau mot : ");
    scanf("%s", new_w);
    printf("Avant remplacement : '%s'\n", v.txt);
    replace_word(&v, old_w, new_w, 1);
    printf("Apres remplacement : '%s' (taille: %zu)\n", v.txt, v.size);

    // 5. Count char
    printf("\n[5] Frequence des caracteres :\n");
    int *freqs = count_char(&v);
    for (int i = 0; i < 256; i++) {
        if (freqs[i] > 0) {
            printf("'%c': %d  ", (char)i, freqs[i]);
        }
    }
    printf("\n");

    // 6. Save
    print_separator();
    printf("[6] Sauvegarde dans 'test.txt'...\n");
    save_varchar(&v, "test.txt");
    printf("Sauvegarde terminee.\n");

    // 7. Load
    print_separator();
    printf("[7] Chargement depuis 'test.txt' dans une nouvelle variable...\n");
    varchar_t v2 = create_varchar(100);
    load_varchar(&v2, "test.txt");
    printf("Chaine chargee : '%s' (taille: %zu)\n", v2.txt, v2.size);

    // Nettoyage
    free_varchar(&v);
    free_varchar(&v2);

    return 0;
}
