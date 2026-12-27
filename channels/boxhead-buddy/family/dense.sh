#!/bin/bash
# Motion check: every 3rd frame, tiny: dense.sh out.jpg beat dur
T=$(python3 -c "print(','.join(f'{i/10:.2f}' for i in range(int($3*10)+0)))"); S=2 PCT=${PCT:-15} ./stills.sh $1 "$2 $T"
