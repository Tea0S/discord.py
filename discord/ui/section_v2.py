"""
The MIT License (MIT)

Copyright (c) 2015-present Rapptz

Permission is hereby granted, free of charge, to any person obtaining a
copy of this software and associated documentation files (the "Software"),
to deal in the Software without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, sublicense,
and/or sell copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
DEALINGS IN THE SOFTWARE.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Generator, List, Literal, Optional, TypeVar, Union, ClassVar

from .item import Item
from .text_display import TextDisplay
from ..enums import ComponentType
from ..utils import get as _utils_get

if TYPE_CHECKING:
    from typing_extensions import Self

    from .view import LayoutView
    from .dynamic import DynamicItem
    from ..components import SectionV2Component

V = TypeVar('V', bound='LayoutView', covariant=True)

__all__ = ('SectionV2',)


class SectionV2(Item[V]):
    r"""Represents a UI Section v2 (Components V2 type 29).

    Supports optional ``leading_accessory`` (Thumbnail only) and
    ``trailing_accessory`` (Thumbnail, Button, or OverflowMenu).

    At least one accessory should be provided. Discord may still staff-gate
    type 29; prefer :class:`Section` when only a trailing accessory is needed
    and Section v2 is unavailable.

    .. versionadded:: 2.8

    Parameters
    ----------
    \*children: Union[:class:`str`, :class:`TextDisplay`]
        The text displays of this section. Up to 3.
    leading_accessory: Optional[:class:`Item`]
        Leading accessory (Thumbnail only).
    trailing_accessory: Optional[:class:`Item`]
        Trailing accessory (Thumbnail, Button, or OverflowMenu).
    id: Optional[:class:`int`]
        The ID of this component. This must be unique across the view.
    """

    __item_repr_attributes__ = (
        'leading_accessory',
        'trailing_accessory',
        'id',
    )
    __discord_ui_section__: ClassVar[bool] = True
    __discord_ui_section_v2__: ClassVar[bool] = True

    __slots__ = (
        '_children',
        '_leading_accessory',
        '_trailing_accessory',
    )

    def __init__(
        self,
        *children: Union[Item[V], str],
        leading_accessory: Optional[Item[V]] = None,
        trailing_accessory: Optional[Item[V]] = None,
        id: Optional[int] = None,
    ) -> None:
        super().__init__()
        if leading_accessory is None and trailing_accessory is None:
            raise ValueError('SectionV2 requires at least one of leading_accessory or trailing_accessory')

        self._children: List[Item[V]] = []
        for child in children:
            self.add_item(child)

        self._leading_accessory: Optional[Item[V]] = None
        self._trailing_accessory: Optional[Item[V]] = None
        if leading_accessory is not None:
            leading_accessory._parent = self
            self._leading_accessory = leading_accessory
        if trailing_accessory is not None:
            trailing_accessory._parent = self
            self._trailing_accessory = trailing_accessory
        self.id = id

    def __repr__(self) -> str:
        return (
            f'<{self.__class__.__name__} children={len(self._children)} '
            f'leading={self._leading_accessory!r} trailing={self._trailing_accessory!r}>'
        )

    @property
    def type(self) -> Literal[ComponentType.section_v2]:
        return ComponentType.section_v2

    @property
    def children(self) -> List[Item[V]]:
        """List[:class:`Item`]: The list of children attached to this section."""
        return self._children.copy()

    @property
    def width(self):
        return 5

    @property
    def _total_count(self) -> int:
        total = 1 + sum(child._total_count for child in self._children)
        if self._leading_accessory is not None:
            total += self._leading_accessory._total_count
        if self._trailing_accessory is not None:
            total += self._trailing_accessory._total_count
        return total

    @property
    def leading_accessory(self) -> Optional[Item[V]]:
        """Optional[:class:`Item`]: The section's leading accessory."""
        return self._leading_accessory

    @leading_accessory.setter
    def leading_accessory(self, value: Optional[Item[V]]) -> None:
        old = getattr(self, '_leading_accessory', None)
        if value is not None and not isinstance(value, Item):
            raise TypeError(f'Expected an Item, got {value.__class__.__name__!r} instead')
        if old is not None:
            if self._view is not None and value is not None:
                self._view._add_count(value._total_count - old._total_count)
            elif self._view is not None and value is None:
                self._view._add_count(-old._total_count)
            old._detach_view()
        elif self._view is not None and value is not None:
            self._view._add_count(value._total_count)

        if value is not None:
            value._update_view(self.view)
            value._parent = self
        self._leading_accessory = value

    @property
    def trailing_accessory(self) -> Optional[Item[V]]:
        """Optional[:class:`Item`]: The section's trailing accessory."""
        return self._trailing_accessory

    @trailing_accessory.setter
    def trailing_accessory(self, value: Optional[Item[V]]) -> None:
        old = getattr(self, '_trailing_accessory', None)
        if value is not None and not isinstance(value, Item):
            raise TypeError(f'Expected an Item, got {value.__class__.__name__!r} instead')
        if old is not None:
            if self._view is not None and value is not None:
                self._view._add_count(value._total_count - old._total_count)
            elif self._view is not None and value is None:
                self._view._add_count(-old._total_count)
            old._detach_view()
        elif self._view is not None and value is not None:
            self._view._add_count(value._total_count)

        if value is not None:
            value._update_view(self.view)
            value._parent = self
        self._trailing_accessory = value

    def _is_v2(self) -> bool:
        return True

    def _swap_item(self, base: Item, new: DynamicItem, custom_id: str) -> None:
        if (
            self.trailing_accessory is not None
            and self.trailing_accessory.is_dispatchable()
            and getattr(self.trailing_accessory, 'custom_id', None) == custom_id
        ):
            self.trailing_accessory = new  # type: ignore

    def walk_children(self) -> Generator[Item[V], None, None]:
        """An iterator that recursively walks through all the children of this section
        and its accessories.

        Yields
        ------
        :class:`Item`
            An item in this section.
        """

        yield from self.children
        if self._leading_accessory is not None:
            yield self._leading_accessory
            yield from self._leading_accessory.walk_children()
        if self._trailing_accessory is not None:
            yield self._trailing_accessory
            yield from self._trailing_accessory.walk_children()

    def _update_view(self, view) -> None:
        self._view = view
        if self._leading_accessory is not None:
            self._leading_accessory._parent = self
            self._leading_accessory._update_view(view)
        if self._trailing_accessory is not None:
            self._trailing_accessory._parent = self
            self._trailing_accessory._update_view(view)
        for child in self._children:
            child._update_view(view)

    def _has_children(self):
        return True

    def content_length(self) -> int:
        """:class:`int`: Returns the total length of all text content in this section."""
        return sum(len(item.content) for item in self._children if isinstance(item, TextDisplay))

    def add_item(self, item: Union[str, Item[Any]]) -> Self:
        """Adds an item to this section.

        This function returns the class instance to allow for fluent-style
        chaining.

        Parameters
        ----------
        item: Union[:class:`str`, :class:`Item`]
            The item to append, if it is a string it automatically wrapped around
            :class:`TextDisplay`.

        Raises
        ------
        TypeError
            An :class:`Item` or :class:`str` was not passed.
        ValueError
            Maximum number of children has been exceeded (3) or (40)
            for the entire view.
        """

        if len(self._children) >= 3:
            raise ValueError('maximum number of children exceeded (3)')

        if not isinstance(item, (Item, str)):
            raise TypeError(f'expected Item or str not {item.__class__.__name__}')

        if self._view:
            self._view._add_count(1)

        item = item if isinstance(item, Item) else TextDisplay(item)
        item._update_view(self.view)
        item._parent = self
        self._children.append(item)

        return self

    def remove_item(self, item: Item[Any]) -> Self:
        """Removes an item from this section."""

        try:
            self._children.remove(item)
        except ValueError:
            pass
        else:
            if self._view:
                self._view._add_count(-1)
            item._detach_view()

        return self

    def find_item(self, id: int, /) -> Optional[Item[V]]:
        """Gets an item with :attr:`Item.id` set as ``id``, or ``None`` if not found."""
        return _utils_get(self.walk_children(), id=id)

    def clear_items(self) -> Self:
        """Removes all the text children from the section (accessories stay)."""
        if self._view:
            self._view._add_count(-len(self._children))

        for item in self._children:
            item._detach_view()
        self._children.clear()
        return self

    @classmethod
    def from_component(cls, component: SectionV2Component) -> Self:
        from .view import _component_to_item

        leading = (
            _component_to_item(component.leading_accessory, None)
            if component.leading_accessory is not None
            else None
        )
        trailing = (
            _component_to_item(component.trailing_accessory, None)
            if component.trailing_accessory is not None
            else None
        )
        self = cls(id=component.id, leading_accessory=leading, trailing_accessory=trailing)
        self.id = component.id
        self._children = [_component_to_item(c, self) for c in component.children]
        return self

    def to_components(self) -> List[Dict[str, Any]]:
        return [component.to_component_dict() for component in self._children]

    def to_component_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            'type': self.type.value,
            'components': self.to_components(),
        }
        if self._leading_accessory is not None:
            data['leading_accessory'] = self._leading_accessory.to_component_dict()
        if self._trailing_accessory is not None:
            data['trailing_accessory'] = self._trailing_accessory.to_component_dict()
        if self.id is not None:
            data['id'] = self.id
        return data
