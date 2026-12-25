# Hidden documents change when the application is shown

Showing SOLIDWORKS also shows documents that were opened while it was hidden. One shown document then keeps the application visible, and setting `ISldWorks.Visible` to false has no effect. Hide those documents again before hiding the application.

In a visible application, closing the last shown document discards every hidden document as well. A batch that retains hidden documents then finds too few of them. Hide a document before closing it while others are open. Both effects were observed in SOLIDWORKS 34.4.1.
