<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int dls(int a)
{
    if (a < 4)
        return 1;
    else
        return dls(a - 1) + dls(a - 3);
}
int main()
{
    int n;
    scanf("%d", &n);
    printf("%d\n", dls(n));
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int dls(int a)
{
    if (a < 4)
        return 1;
    else
        return dls(a - 1) + dls(a - 3);
}
int main()
{
    int n;
    scanf("%d", &n);
    printf("%d\n", dls(n));
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}