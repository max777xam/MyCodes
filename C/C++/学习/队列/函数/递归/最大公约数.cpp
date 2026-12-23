<<<<<<< HEAD
#include <bits/stdc++.h>
using namespace std;
int gcd(int a, int b)
{
    return b == 0 ? a : gcd(b, a % b);
}
int main()
{
    int a, b;
    scanf("%d%d", &a, &b);
    printf("gcd=%d", gcd(a, b));
    return 0;
=======
#include <bits/stdc++.h>
using namespace std;
int gcd(int a, int b)
{
    return b == 0 ? a : gcd(b, a % b);
}
int main()
{
    int a, b;
    scanf("%d%d", &a, &b);
    printf("gcd=%d", gcd(a, b));
    return 0;
>>>>>>> 343c46a44a4c97878748ff1394bdeed9abac4b04
}