<<<<<<< HEAD
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main()
{
    int n = 0;
    for (int i = 1904; i <= 2000; i += 4)
    {
        printf("%d ", i);
        n++;
        if (n % 3 == 0)
        {
            printf("\n");
        }
    }
    return 0;
=======
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main()
{
    int n = 0;
    for (int i = 1904; i <= 2000; i += 4)
    {
        printf("%d ", i);
        n++;
        if (n % 3 == 0)
        {
            printf("\n");
        }
    }
    return 0;
>>>>>>> 93671bf0cfa0974a027dc26aad18714225390e13
}