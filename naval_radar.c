/*
 * Training Lab 2 - Naval Radar (1h30)
 * Author:
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

/* Grid and fleet settings */
#define GRID_SIZE 5
#define NB_SHIPS 4
#define MAX_SHOTS (GRID_SIZE * GRID_SIZE)
#define DEFAULT_SEED 42
#define SONAR_RADIUS 1

/* Cell states */
#define CELL_WATER 0
#define CELL_SHIP 1
#define CELL_MISS 2
#define CELL_HIT 3

/* Shot return statuses */
#define SHOT_INVALID -1
#define SHOT_MISS 0
#define SHOT_HIT 1
#define SHOT_ALREADY 2

/* Menu choices */
#define CHOICE_QUIT 0
#define CHOICE_RANDOM 1
#define CHOICE_DEMO 2
#define CHOICE_RADAR 3
#define CHOICE_SONAR 4
#define CHOICE_FIRE 5
#define CHOICE_REPORT 6

/* Status and exit codes */
#define READ_EOF 0
#define READ_OK 1
#define EXIT_OK 0
#define EXIT_EOF 1
#define NO_SHIP_DIST -1.0

/* Provided helpers */
void print_menu(void);
int read_int(const char *prompt, int min, int max, int *value);

/* Functions to implement */
void clear_grid(int grid[][GRID_SIZE]);
void place_ships_random(int grid[][GRID_SIZE], int ship_count);
void place_ships_demo(int grid[][GRID_SIZE]);
void print_radar(const int grid[][GRID_SIZE]);
int count_ships_remaining(const int grid[][GRID_SIZE]);
int sonar_scan(const int grid[][GRID_SIZE], int row, int col);
double nearest_ship_distance(const int grid[][GRID_SIZE], int row, int col);
int fire_shot(int grid[][GRID_SIZE], int row, int col, double *nearest_dist);
double min_distance(const double distances[], int n);

void print_menu(void)
{
    printf("=========== NAVAL RADAR ===========\n");
    printf("  %d - Deploy random fleet\n", CHOICE_RANDOM);
    printf("  %d - Load demonstration fleet\n", CHOICE_DEMO);
    printf("  %d - Show radar\n", CHOICE_RADAR);
    printf("  %d - Sonar scan (3x3)\n", CHOICE_SONAR);
    printf("  %d - Fire shot\n", CHOICE_FIRE);
    printf("  %d - Mission report\n", CHOICE_REPORT);
    printf("  %d - Quit\n", CHOICE_QUIT);
    printf("===================================\n");
}

int read_int(const char *prompt, int min, int max, int *value)
{
    if (value == NULL) {
        return READ_EOF;
    }
    int valid = 0;
    int scan_result;
    int c;
    do {
        printf("%s [%d..%d] : ", prompt, min, max);
        scan_result = scanf("%d", value);
        if (scan_result == EOF) {
            fprintf(stderr, "Unexpected end of input.\n");
            return READ_EOF;
        }
        valid = (scan_result == 1) && (*value >= min) && (*value <= max);
        while ((c = getchar()) != '\n' && c != EOF) { }
        if (!valid) {
            printf("Invalid input, try again.\n");
        }
    } while (!valid);
    return READ_OK;
}

int main(int argc, char *argv[])
{
    /* TODO: seed srand ONCE using argc/argv or DEFAULT_SEED */
    /* TODO: declare grid, miss_distances and counters BEFORE while */
    (void)argc;
    (void)argv;

    return EXIT_OK;
}