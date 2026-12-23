<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n, a[10001];
    scanf("%d", &n);
    for (int i = 1; i <= n; i++)
    {
        scanf("%d", &a[i]);
    }
    for (int i = 1; i < n; i++)
    {
        for (int j = i + 1; j <= n; j++)
        {
            if (a[j] < a[i])
                swap(a[i], a[j]);
        }
    }
    for (int i = 1; i <= n; i++)
    {
        printf("%d ", a[i]);
    }
    printf("\n");
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int main()
{
    int n, a[10001];
    scanf("%d", &n);
    for (int i = 1; i <= n; i++)
    {
        scanf("%d", &a[i]);
    }
    for (int i = 1; i < n; i++)
    {
        for (int j = i + 1; j <= n; j++)
        {
            if (a[j] < a[i])
                swap(a[i], a[j]);
        }
    }
    for (int i = 1; i <= n; i++)
    {
        printf("%d ", a[i]);
    }
    printf("\n");
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}