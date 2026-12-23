<<<<<<< HEAD
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main()
{
    int n;
    scanf("%d", &n);
    int sum1 = 0, sum2 = 0;
    for (int i = 1; i <= n; i++)
    {
        if (i % 2 == 1)
            sum1 += i;
        else
            sum2 += i;
    }
    printf("%d %d\n", sum1, sum2);
    return 0;
=======
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main()
{
    int n;
    scanf("%d", &n);
    int sum1 = 0, sum2 = 0;
    for (int i = 1; i <= n; i++)
    {
        if (i % 2 == 1)
            sum1 += i;
        else
            sum2 += i;
    }
    printf("%d %d\n", sum1, sum2);
    return 0;
>>>>>>> 93671bf0cfa0974a027dc26aad18714225390e13
}