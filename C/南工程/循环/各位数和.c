<<<<<<< HEAD
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main()
{
    int n, sum = 0;
    scanf("%d", &n);
    while (n != 0)
    {
        sum += n % 10;
        n /= 10;
    }
    printf("%d", sum);
    return 0;
=======
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main()
{
    int n, sum = 0;
    scanf("%d", &n);
    while (n != 0)
    {
        sum += n % 10;
        n /= 10;
    }
    printf("%d", sum);
    return 0;
>>>>>>> 93671bf0cfa0974a027dc26aad18714225390e13
}