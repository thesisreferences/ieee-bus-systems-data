function ieee33_load_flow(open_lines)
% Load flow for the IEEE 33-bus feeder (Baran and Wu, 1989), backward/forward sweep.
% Works in MATLAB and in GNU Octave, no toolbox needed. Keep the two CSV files in the same folder.
%   ieee33_load_flow                    base case, lines 33 to 37 open
%   ieee33_load_flow([7 9 14 32 37])    the setting with the lowest losses
% From https://thesisreferences.com/blog/ieee-33-bus-system-data . Free to use and change.
if nargin < 1, open_lines = 33:37; end
here  = fileparts(mfilename('fullpath'));
lines = read_numbers(fullfile(here, 'ieee33-lines.csv'), 5);   % line, from, to, r (ohm), x (ohm)
loads = read_numbers(fullfile(here, 'ieee33-loads.csv'), 3);   % bus, kW, kVAr
n = size(loads, 1);
s = (loads(:, 2) + 1i * loads(:, 3)) * 1e3 / 3;                % W per phase
source = 12.66e3 / sqrt(3);

% Walk outwards from bus 1: every bus gets one parent and the line that feeds it.
used = lines(~ismember(lines(:, 1), open_lines), :);
parent = zeros(n, 1);  z = zeros(n, 1);  order = 1;  k = 1;
while k <= numel(order)
    a = order(k);
    for r = 1:size(used, 1)
        if used(r, 2) == a, b = used(r, 3); elseif used(r, 3) == a, b = used(r, 2); else, continue, end
        if b == parent(a), continue, end
        if b == 1 || parent(b) > 0, error('The network has a loop. Open one more line.'), end
        parent(b) = a;  z(b) = used(r, 4) + 1i * used(r, 5);  order(end + 1) = b; %#ok<AGROW>
    end
    k = k + 1;
end
if numel(order) ~= n, error('Some buses are not connected. Close one more line.'), end

v = source * ones(n, 1);
for round = 1:1000
    current = conj(s ./ v);                                    % what each load draws
    for b = fliplr(order(2:end))                               % backward: add the currents up
        current(parent(b)) = current(parent(b)) + current(b);
    end
    before = v;
    for b = order(2:end)                                       % forward: subtract the voltage drops
        v(b) = v(parent(b)) - z(b) * current(b);
    end
    if max(abs(v - before)) < 1e-10 * source, break, end
end
others = order(2:end);
loss = 3 * sum(abs(current(others)).^2 .* z(others)) / 1e3;
[lowest, bus] = min(abs(v) / source);
fprintf('Open lines: %s\n', mat2str(open_lines));
fprintf('Losses: %.2f kW and %.2f kVAr\n', real(loss), imag(loss));
fprintf('Lowest voltage: %.4f p.u. at bus %d\n', lowest, bus);
end

function rows = read_numbers(name, columns)
% The first columns of a CSV file as numbers, without its heading.
f = fopen(name, 'r');
if f < 0, error('Put %s in the same folder as this program.', name), end
fgetl(f);  rows = [];  text = fgetl(f);
while ischar(text)
    parts = strsplit(strtrim(text), ',');
    if numel(parts) >= columns, rows(end + 1, :) = str2double(parts(1:columns)); end %#ok<AGROW>
    text = fgetl(f);
end
fclose(f);
end
