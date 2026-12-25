function result = ieee_load_flow(system)
% Load flow (Newton-Raphson) for an IEEE test system, in MATLAB or GNU Octave, no toolbox needed.
%   ieee_load_flow('ieee14')
% reads ieee14-buses.csv, ieee14-generators.csv and ieee14-branches.csv from this folder and prints
% the solved case. Works the same for the other systems on https://thesisreferences.com .
% Free to use and change.
if nargin < 1, system = 'ieee14'; end
base = 100;                                                    % MVA
buses = read_table(system, 'buses');  generators = read_table(system, 'generators');  branches = read_table(system, 'branches');
n = numel(buses.bus);
[~, f] = ismember(branches.from_bus, buses.bus);  [~, t] = ismember(branches.to_bus, buses.bus);

% 1. The admittance matrix, with taps, phase shifts, line charging and shunts.
y = 1 ./ (branches.r_pu + 1i * branches.x_pu);  half = 0.5i * branches.b_total_pu;
tap = branches.tap_at_from_bus;  tap(tap == 0) = 1;
if isfield(branches, 'shift_deg'), tap = tap .* exp(1i * pi / 180 * branches.shift_deg); end
shunt = 1i * buses.shunt_mvar_at_1pu;
if isfield(buses, 'shunt_mw_at_1pu'), shunt = shunt + buses.shunt_mw_at_1pu; end
Y = diag(shunt / base);
for k = 1:numel(f)
    Y(f(k), f(k)) = Y(f(k), f(k)) + (y(k) + half(k)) / abs(tap(k))^2;
    Y(t(k), t(k)) = Y(t(k), t(k)) + y(k) + half(k);
    Y(f(k), t(k)) = Y(f(k), t(k)) - y(k) / conj(tap(k));
    Y(t(k), f(k)) = Y(t(k), f(k)) - y(k) / tap(k);
end

% 2. What is given: loads, generator output, and the voltage at generator buses.
demand = (buses.load_mw + 1i * buses.load_mvar) / base;
output = zeros(n, 1);  size_ = ones(n, 1);  held = false(n, 1);
for g = 1:numel(generators.bus)
    k = find(buses.bus == generators.bus(g));
    output(k) = output(k) + generators.output_mw(g) / base;  size_(k) = generators.voltage_setpoint_pu(g);  held(k) = true;
end
slack = strcmp(buses.type, 'slack');  angles = find(~slack);  loads = find(~held);
want = output - demand;

% 3. Newton-Raphson: correct angles and voltages until the powers fit.
angle_ = zeros(n, 1);  solved = false;
for rounds = 0:50
    V = size_ .* exp(1i * angle_);  current = Y * V;
    miss = V .* conj(current) - want;
    wrong = [real(miss(angles)); imag(miss(loads))];
    if max(abs(wrong)) < 1e-10, solved = true; break, end
    by_angle = 1i * diag(V) * conj(diag(current) - Y * diag(V));
    unit = diag(V ./ abs(V));
    by_size = diag(V) * conj(Y * unit) + conj(diag(current)) * unit;
    J = [real(by_angle(angles, angles)), real(by_size(angles, loads)); imag(by_angle(loads, angles)), imag(by_size(loads, loads))];
    step = -J \ wrong;
    angle_(angles) = angle_(angles) + step(1:numel(angles));
    size_(loads) = size_(loads) + step(numel(angles) + 1:end);
end
if ~solved, error('No solution found. Check the data.'), end

made = (V .* conj(Y * V) + demand) * base;
from = V(f) .* conj((y + half) ./ abs(tap).^2 .* V(f) - y ./ conj(tap) .* V(t)) * base;
to = V(t) .* conj((y + half) .* V(t) - y ./ tap .* V(f)) * base;
result = struct('bus', buses.bus, 'voltage', abs(V), 'angle', angle(V) * 180 / pi, 'made', made, 'from', from, 'to', to, 'losses', real(sum(from + to)));

fprintf('%s: solved in %d rounds\n', system, rounds);
fprintf('Load: %.1f MW and %.1f MVAr\n', real(sum(demand)) * base, imag(sum(demand)) * base);
fprintf('Losses: %.2f MW\n', result.losses);
fprintf('Bus   Voltage (p.u.)   Angle (deg)       MW     MVAr\n');
for k = 1:n
    fprintf('%3d%14.4f%14.2f', buses.bus(k), result.voltage(k), result.angle(k));
    if held(k), fprintf('%9.1f%9.1f', round([real(made(k)) imag(made(k))] * 10) / 10 + 0); end
    fprintf('\n');
end
if nargout == 0, clear result, end
end

function columns = read_table(system, name)
% A CSV file with a heading as one struct field per column; numbers as numbers, the bus type as text.
file = fullfile(fileparts(mfilename('fullpath')), [system '-' name '.csv']);
h = fopen(file, 'r');
if h < 0, error('Put %s-%s.csv in the same folder as this program.', system, name), end
heads = strsplit(strtrim(fgetl(h)), ',');  cells = {};  line = fgetl(h);
while ischar(line)
    if ~isempty(strtrim(line)), cells(end + 1, :) = strsplit(strtrim(line), ',', 'CollapseDelimiters', false); end %#ok<AGROW>
    line = fgetl(h);
end
fclose(h);
for c = 1:numel(heads)
    if strcmp(heads{c}, 'type'), columns.(heads{c}) = cells(:, c); else, columns.(heads{c}) = str2double(cells(:, c)); end
end
end
