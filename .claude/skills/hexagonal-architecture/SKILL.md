---
name: hexagonal-architecture
description: Crée ou structure un projet selon l'architecture hexagonale (ports & adapters). À utiliser quand l'utilisateur demande de créer, initialiser ou scaffolder un projet/service/module, ou de réorganiser du code en hexagonal, "ports et adapters" ou "clean architecture".
---

# Architecture hexagonale

Crée un projet où le domaine métier est isolé de toute technologie (framework, base de données, HTTP, etc.).

## Règle fondamentale

**Les dépendances pointent toujours vers l'intérieur.**

```
infrastructure ──▶ application ──▶ domain
(adapters)         (use cases)     (cœur métier)
```

- `domain` ne dépend de rien (ni framework, ni I/O, ni librairie technique).
- `application` dépend uniquement de `domain` et définit les **ports**.
- `infrastructure` dépend de `application` et `domain`, et implémente les ports (**adapters**).

## Structure de référence

Adapter les noms au langage et aux conventions du projet, mais conserver les trois couches :

```
src/
├── domain/                  # Cœur métier, pur
│   ├── model/               # Entités, value objects, agrégats
│   ├── event/               # Événements de domaine (optionnel)
│   └── error/               # Erreurs métier
├── application/
│   ├── port/
│   │   ├── in/              # Ports entrants : interfaces des use cases
│   │   └── out/             # Ports sortants : repositories, gateways, horloge...
│   └── usecase/             # Implémentation des ports entrants
└── infrastructure/
    ├── adapter/
    │   ├── in/              # REST, CLI, messaging consumer, GraphQL...
    │   └── out/             # Persistance, clients HTTP, mail, file system...
    └── config/              # Câblage / injection de dépendances, point d'entrée
```

## Démarche

1. **Comprendre le besoin** : identifier le langage, le gestionnaire de build et les use cases principaux. Demander uniquement ce qui ne peut pas être déduit.
2. **Créer l'arborescence** ci-dessus, avec la configuration de build du langage choisi.
3. **Modéliser le domaine d'abord** : entités et value objects, sans annotation de framework ni import technique.
4. **Définir les ports** :
   - Port entrant = un use case (`CreateOrder`, `GetUserProfile`) exposé à l'extérieur.
   - Port sortant = ce dont le use case a besoin (`OrderRepository`, `PaymentGateway`, `Clock`), exprimé dans le langage du métier, pas de la technique.
5. **Implémenter les use cases** en ne dépendant que des ports et du domaine.
6. **Écrire les adapters** : un adapter entrant traduit une requête externe en appel de port entrant ; un adapter sortant implémente un port sortant avec la technologie choisie. Les DTO et modèles de persistance restent dans l'infrastructure et sont mappés vers le domaine.
7. **Câbler** dans `infrastructure/config` (composition root) : seul endroit où les implémentations concrètes sont instanciées et injectées.
8. **Écrire les tests** (voir ci-dessous).

## Exemple en Kotlin

Package racine `com.example.shop`, use case « passer une commande ».

```kotlin
// domain/model/Order.kt — aucune dépendance technique
package com.example.shop.domain.model

@JvmInline value class OrderId(val value: String)

data class Order(val id: OrderId, val lines: List<OrderLine>) {
    init { require(lines.isNotEmpty()) { "An order needs at least one line" } }
    val total: Money get() = lines.fold(Money.ZERO) { acc, l -> acc + l.price }
}
```

```kotlin
// application/port/in/PlaceOrder.kt — port entrant
package com.example.shop.application.port.`in`

interface PlaceOrder {
    fun execute(command: PlaceOrderCommand): OrderId
}

data class PlaceOrderCommand(val lines: List<OrderLine>)
```

```kotlin
// application/port/out/OrderRepository.kt — port sortant, langage métier
package com.example.shop.application.port.out

interface OrderRepository {
    fun save(order: Order)
    fun findById(id: OrderId): Order?
}
```

```kotlin
// application/usecase/PlaceOrderUseCase.kt — ne dépend que des ports et du domaine
package com.example.shop.application.usecase

class PlaceOrderUseCase(
    private val orders: OrderRepository,
    private val ids: IdGenerator,
) : PlaceOrder {
    override fun execute(command: PlaceOrderCommand): OrderId {
        val order = Order(OrderId(ids.next()), command.lines)
        orders.save(order)
        return order.id
    }
}
```

```kotlin
// infrastructure/adapter/out/JpaOrderRepository.kt — adapter sortant
package com.example.shop.infrastructure.adapter.out

class JpaOrderRepository(private val jpa: OrderJpaDao) : OrderRepository {
    override fun save(order: Order) { jpa.save(order.toEntity()) }
    override fun findById(id: OrderId): Order? = jpa.findById(id.value).orElse(null)?.toDomain()
}
```

```kotlin
// infrastructure/adapter/in/OrderController.kt — adapter entrant
package com.example.shop.infrastructure.adapter.`in`

@RestController
class OrderController(private val placeOrder: PlaceOrder) {
    @PostMapping("/orders")
    fun place(@RequestBody body: PlaceOrderRequest): ResponseEntity<PlaceOrderResponse> {
        val id = placeOrder.execute(body.toCommand())
        return ResponseEntity.status(CREATED).body(PlaceOrderResponse(id.value))
    }
}
```

```kotlin
// infrastructure/config/BeanConfig.kt — composition root
@Configuration
class BeanConfig {
    @Bean fun placeOrder(orders: OrderRepository, ids: IdGenerator): PlaceOrder =
        PlaceOrderUseCase(orders, ids)
}
```

Test du use case avec un fake en mémoire (voir `given-when-then-tests`) :

```kotlin
class InMemoryOrderRepository : OrderRepository {
    private val store = mutableMapOf<OrderId, Order>()
    override fun save(order: Order) { store[order.id] = order }
    override fun findById(id: OrderId) = store[id]
}

class PlaceOrderUseCaseTest {
    private val orders = InMemoryOrderRepository()
    private val useCase = PlaceOrderUseCase(orders, FixedIdGenerator("o-1"))

    @Test
    fun `given one valid line, when placing order, then order is saved`() {
        // given
        val command = PlaceOrderCommand(listOf(anOrderLine()))

        // when
        val id = useCase.execute(command)

        // then
        assertThat(orders.findById(id)).isNotNull()
    }
}
```

Test d'architecture (ArchUnit ou Konsist) pour garder la règle de dépendance :

```kotlin
@Test
fun `given domain package, when checking dependencies, then it depends on nothing outward`() {
    Konsist.scopeFromProject()
        .files.withPackage("..domain..")
        .assertTrue { f -> f.imports.none { it.name.contains(".application.") || it.name.contains(".infrastructure.") } }
}
```

## Stratégie de tests

- **Domaine** : tests unitaires purs, sans mock.
- **Use cases** : tests unitaires avec des adapters sortants en mémoire (fakes) plutôt que des mocks quand c'est possible.
- **Adapters** : tests d'intégration (base réelle ou conteneur, serveur HTTP de test).
- Quelques tests de bout en bout sur le câblage complet.

Si le skill `given-when-then-tests` est disponible, l'appliquer pour le nommage des tests.

## À éviter

- Annotations/imports de framework (ORM, JSON, DI) dans `domain`.
- Retourner des entités de persistance ou des DTO HTTP depuis un use case.
- Un port sortant calqué sur l'API d'une technologie (`SqlExecutor`) au lieu du besoin métier (`OrderRepository`).
- Un adapter qui appelle directement un autre adapter : tout passe par les ports.
- Logique métier dans un controller ou un repository.

## Vérification finale

Avant de conclure, vérifier qu'aucun fichier de `domain/` n'importe depuis `application/` ou `infrastructure/`, et qu'aucun fichier de `application/` n'importe depuis `infrastructure/`. Si le langage s'y prête, proposer un test d'architecture (ArchUnit, dependency-cruiser, import-linter, etc.) qui garde cette règle.
