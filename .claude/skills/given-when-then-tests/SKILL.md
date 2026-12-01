---
name: given-when-then-tests
description: Impose le nommage des tests au format given...when...then. À utiliser dès que l'on écrit, génère, renomme ou revoit des tests (unitaires, intégration, e2e), quel que soit le langage ou le framework.
---

# Nommage des tests : given…when…then

Chaque test doit se nommer selon le scénario qu'il vérifie :

```
`given <contexte> when <action> then <résultat attendu>`
```

- **given** : l'état initial / les préconditions.
- **when** : l'action ou l'événement déclenché (une seule).
- **then** : le résultat observable attendu.

## Règles

1. Les trois parties sont **toujours présentes** et dans cet ordre.
2. Le nom décrit un **comportement métier**, pas une implémentation (`thenOrderIsRejected`, pas `thenCallsRepositorySave`).
3. **Un seul `when` par test.** S'il y en a plusieurs, scinder le test.
4. Pas de nom générique (`test1`, `shouldWork`, `testCreate`).
5. Le corps du test suit la même structure, avec des sections `// given`, `// when`, `// then` (ou `# given` etc.) séparées par une ligne vide.
6. Respecter la convention de casse du langage en gardant les mots-clés `given`, `when`, `then` bien visibles.

## Conventions par langage

| Langage | Format |
|---|---|
| Kotlin | noms entre backticks avec espaces : ``` `given empty cart, when adding item, then cart contains one item` ``` |
| Java / C# | `givenEmptyCart_whenAddingItem_thenCartContainsOneItem` |
| JS / TS (Jest, Vitest) | `it('given an empty cart, when adding an item, then the cart contains one item')` |
| Python (pytest) | `test_given_empty_cart_when_adding_item_then_cart_contains_one_item` |
| Go | `TestGivenEmptyCart_WhenAddingItem_ThenCartContainsOneItem` |
| Rust | `given_empty_cart_when_adding_item_then_cart_contains_one_item` |

Si le projet a déjà une convention de casse ou de préfixe (`test_`, `Test`), la conserver en gardant la structure given/when/then.

## Exemple

```kotlin
class OrderTest {

    @Test
    fun `given expired coupon, when applying to order, then order total is unchanged`() {
        // given
        val order = anOrder(total = 100)
        val coupon = anExpiredCoupon()

        // when
        order.apply(coupon)

        // then
        assertThat(order.total).isEqualTo(100)
    }

    @Test
    fun `given negative amount, when creating money, then invalid amount is raised`() {
        // given
        val amount = -1

        // when
        val action = { Money(amount) }

        // then
        assertThrows<InvalidAmountException> { action() }
    }
}
```

En Kotlin, toujours utiliser les noms entre backticks avec espaces (lisibles dans les rapports de test) ; ne pas utiliser le style `camelCase_underscore`.

## Mauvais → bon

| Mauvais | Bon |
|---|---|
| `testAddItem` | `given empty cart, when adding item, then cart contains one item` |
| `shouldThrowException` | `given negative amount, when creating money, then invalid amount is raised` |
| `given user, when saving and loading, then same` (2 actions) | deux tests distincts |

## Application

- Pour du **nouveau code de test** : nommer directement au format.
- Pour une **revue ou du code existant** : lister les tests non conformes et proposer le renommage ; ne renommer en masse que si l'utilisateur le demande.
- Si le contexte (`given`) est identique pour plusieurs tests, le factoriser dans un setup, mais le garder explicite dans le nom du test.
