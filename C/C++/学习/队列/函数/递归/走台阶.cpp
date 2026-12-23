<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int steps(int a)
{
    if (a == 1)
        return 1;
    if (a == 2)
        return 2;
    else
        return steps(a - 1) + steps(a - 2);
}
int main()
{
    int a;
    scanf("%d", &a);
    printf("%d", steps(a));
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int steps(int a)
{
    if (a == 1)
        return 1;
    if (a == 2)
        return 2;
    else
        return steps(a - 1) + steps(a - 2);
}
int main()
{
    int a;
    scanf("%d", &a);
    printf("%d", steps(a));
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}