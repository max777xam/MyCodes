#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main()
{
    char c;
    printf("������һ���ַ���");
    scanf("%c", &c);
    if (c >= 'a' && c <= 'z')
        printf("�������Сд��ĸ\n");
    else if (c >= 'A' && c <= 'Z')
        printf("������Ǵ�д��ĸ\n");
    else if (c >= '0' && c <= '9')
        printf("�����������\n");
    else
        printf("������������ַ�\n");
    return 0;
}