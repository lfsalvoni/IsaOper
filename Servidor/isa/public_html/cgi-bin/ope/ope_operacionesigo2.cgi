#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use Date::Simple('date','today','ymd');
use CGI;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::OpeListado;
use Ope::Operacion;
use Ope::ProveedorBuque;
use Ope::Sucursal;
use Ope::Cliente;
use Std::HTMLObject;
use Tango::Recibo;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;
use Ope::Cliente;
use CGI::Carp qw(fatalsToBrowser);



my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="operacionesigo";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $id_puerto_input		= $param->getparam("puerto");
my $cliente				= $param->getparam("cliente");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

my $q;

if ($action eq "listar"){
	$q = CGI->new;
}
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglooperaciones ;
my $cantoperaciones = 0;


if ($forminput->getfield('id_sucursal'))
	{$id_sucursal_input = $forminput->getfield('id_sucursal');}	
	


&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formopsigo);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			$camposform->{'script_campos'}  = &armoJavaScript;

			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Operaciones');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= "ope_operacionesigo2.cgi?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		} elsif ($action eq "listar")
		{			
			my $resultado =&listoOperacionesIgo($q);	
			if ( $q->param('salida') eq 'EX') {
			
				$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";
			} else	{
				$pantalla=$resultado;
			}
					

		}  else
		{ $pantalla = "Acción Inválida";}
		
		#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados de Operaciones IGO');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
		
	return 1;
}
	
	


###########################################
# Listado Operaciones Igo
###########################################
sub listoOperacionesIgo(){


    my $forminput	        = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
    my $listado_html	="";	
    my $cliente_aux	="";	
    my $cod_client	= "";	
	my $opelistaux;
	$Std::Config::debugging_digikol->ShowOnDebug('**---------------------------- LISTADO OPERACIONES -------------------------** <br>');
    
    # Imprime el tabla en pantalla
	$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	$listado_html .= armoEncabezadoTablaOperaciones($listado_html, 'FULL');
    
	
	my $fechaaux = Std::Fecha->new();
    my $query		= Std::Query->new($conexionbd->conexion());

	
	my $query_create = "
	
				CREATE TABLE #TempIngresos (
					COD_CLASIF VARCHAR(50),
					fecha_primer_ingreso datetime,
					cod_client_rec VARCHAR(50),
					RAZON_SOCI_rec VARCHAR(100),
					COD_VENDED_rec VARCHAR(50),
					desc_banco VARCHAR(100),
					ingresos DECIMAL(18, 2),
					nci DECIMAL(18, 2),
					cod_client_nci VARCHAR(50),
					RAZON_SOCI_nci VARCHAR(100),
					COD_VENDED_nci VARCHAR(50)
					
				);
				
				INSERT INTO #TempIngresos (cod_clasif, fecha_primer_ingreso, cod_client_rec, RAZON_SOCI_rec, COD_VENDED_rec, desc_banco, ingresos, nci, cod_client_nci, RAZON_SOCI_nci, COD_VENDED_nci )
				
				select case when a.COD_CLASIF is not null then a.COD_CLASIF else b.COD_CLASIF end as cod_clasif,
				a.fecha_primer_ingreso,
				a.COD_CLIENT as cod_client_rec,
				a.RAZON_SOCI as razon_soci_rec,
				a.COD_VENDED as cod_vended_rec,
				a.descripcio,
				a.ingresos,
				b.nci,
				b.COD_CLIENT as cod_client_nci,
				b.RAZON_SOCI as razon_soci_nci,
				b.cod_vended as cod_vended_nci

				from (

				SELECT SUM(rec.unidades) AS ingresos,
									min(fecha_emis) as fecha_primer_ingreso,
									rec.cod_client,
									cli.RAZON_SOCI,
									rec.COD_VENDED,
									case when idb.descripcion_isa is not null then idb.descripcion_isa else cuen.DESCRIPCIO collate Modern_Spanish_CI_AS end as descripcio ,
									rec.COD_CLASIF
				FROM [isa_2005_solo_informes].[dbo].[GVA12] rec
				LEFT JOIN [isa_2005_solo_informes].[dbo].[SBA05] tes ON rec.n_comp = tes.N_COMP
																	AND rec.t_comp = tes.COD_COMP
				LEFT JOIN [isa_2005_solo_informes].[dbo].[SBA01] cuen ON cuen.COD_CTA = tes.COD_CTA
				LEFT JOIN isa_desc_bancos idb on cuen.COD_CTA = idb.cod_cta
				JOIN [isa_2005_solo_informes].[dbo].[BANCO] ban ON cuen.ID_BANCO = ban.ID_BANCO
				LEFT JOIN [isa_2005_solo_informes].[dbo].[GVA14] cli ON rec.COD_CLIENT = cli.COD_CLIENT
				WHERE rec.t_comp = 'REC'
					AND CA_973_RECIBO_DE_CANCELACION = 'NO'
					AND D_H = 'D'
					AND (rec.COD_CLASIF LIKE '%24' or rec.COD_CLASIF LIKE '%25')
					AND rec.estado <> 'ANU'
				GROUP BY rec.cod_client,
						RAZON_SOCI,
						rec.COD_VENDED,
						cuen.DESCRIPCIO,
						idb.descripcion_isa,
						rec.COD_CLASIF

				UNION ALL

				SELECT SUM(rec.unidades) AS ingresos,
					min(fecha_emis) as fecha_primer_ingreso,
					rec.cod_client,
					cli.RAZON_SOCI,
					rec.COD_VENDED,
					case when idb.descripcion_isa is not null then idb.descripcion_isa else cuen.DESCRIPCIO collate Modern_Spanish_CI_AS end as descripcio ,
					rec.COD_CLASIF
				FROM indep_uy.[dbo].[GVA12] rec
				LEFT JOIN indep_uy.[dbo].[SBA05] tes ON rec.n_comp = tes.N_COMP
																	AND rec.t_comp = tes.COD_COMP
				LEFT JOIN indep_uy.[dbo].[SBA01] cuen ON cuen.COD_CTA = tes.COD_CTA
				LEFT JOIN isa_desc_bancos idb on cuen.COD_CTA = idb.cod_cta
				JOIN indep_uy.[dbo].[BANCO] ban ON cuen.ID_BANCO = ban.ID_BANCO
				LEFT JOIN indep_uy.[dbo].[GVA14] cli ON rec.COD_CLIENT = cli.COD_CLIENT
				WHERE rec.t_comp = 'REC'
					AND CA_973_RECIBO_DE_CANCELACION = 'NO'
					AND D_H = 'D'
					AND (rec.COD_CLASIF LIKE '%24' or rec.COD_CLASIF LIKE '%25')
					AND rec.estado <> 'ANU'
				GROUP BY rec.cod_client,
						RAZON_SOCI,
						rec.COD_VENDED,
						cuen.DESCRIPCIO,
						idb.descripcion_isa,
						rec.COD_CLASIF

				UNION ALL

				SELECT SUM(rec.unidades) AS ingresos,
					min(fecha_emis) as fecha_primer_ingreso,
					rec.cod_client,
					cli.RAZON_SOCI,
					rec.COD_VENDED,
					case when idb.descripcion_isa is not null then idb.descripcion_isa else cuen.DESCRIPCIO collate Modern_Spanish_CI_AS end as descripcio ,
					rec.COD_CLASIF
				FROM isa_uy.[dbo].[GVA12] rec
				LEFT JOIN isa_uy.[dbo].[SBA05] tes ON rec.n_comp = tes.N_COMP
																	AND rec.t_comp = tes.COD_COMP
				LEFT JOIN isa_uy.[dbo].[SBA01] cuen ON cuen.COD_CTA = tes.COD_CTA
				LEFT JOIN isa_desc_bancos idb on cuen.COD_CTA = idb.cod_cta
				JOIN isa_uy.[dbo].[BANCO] ban ON cuen.ID_BANCO = ban.ID_BANCO
				LEFT JOIN isa_uy.[dbo].[GVA14] cli ON rec.COD_CLIENT = cli.COD_CLIENT
				WHERE rec.t_comp = 'REC'
					AND CA_973_RECIBO_DE_CANCELACION = 'NO'
					AND D_H = 'D'
					AND (rec.COD_CLASIF LIKE '%24' or rec.COD_CLASIF LIKE '%25')
					AND rec.estado <> 'ANU'
				GROUP BY rec.cod_client,
						RAZON_SOCI,
						rec.COD_VENDED,
						cuen.DESCRIPCIO,
						idb.descripcion_isa,
						rec.COD_CLASIF


						) a


				full outer join 

				(
				SELECT SUM(rec.unidades) AS nci,
					--min(fecha_emis) as fecha_primer_ingreso,
					rec.cod_client,
					cli.RAZON_SOCI,
					rec.COD_VENDED,
					rec.COD_CLASIF
				FROM [isa_2005_solo_informes].[dbo].[GVA12] rec
				LEFT JOIN [isa_2005_solo_informes].[dbo].[GVA14] cli ON rec.COD_CLIENT = cli.COD_CLIENT
				LEFT JOIN [isa_2005_solo_informes].[dbo].[GVA53] li on rec.N_COMP = li.n_comp
				WHERE rec.t_comp = 'NCI'
					AND (rec.COD_CLASIF LIKE '%24' or rec.COD_CLASIF LIKE '%25')
					AND rec.estado <> 'ANU'
					AND li.COD_ARTICU = 'REC'
				GROUP BY rec.cod_client,
						RAZON_SOCI,
						rec.COD_VENDED,
						rec.COD_CLASIF
												
				UNION ALL


				SELECT SUM(rec.unidades) AS nci,
					--min(fecha_emis) as fecha_primer_ingreso,
					rec.cod_client,
					cli.RAZON_SOCI,
					rec.COD_VENDED,
					rec.COD_CLASIF
				FROM indep_uy.[dbo].[GVA12] rec
				LEFT JOIN indep_uy.[dbo].[GVA14] cli ON rec.COD_CLIENT = cli.COD_CLIENT
				LEFT JOIN indep_uy.[dbo].[GVA53] li on rec.N_COMP = li.n_comp
				WHERE rec.t_comp = 'NCI'
					AND (rec.COD_CLASIF LIKE '%24' or rec.COD_CLASIF LIKE '%25')
					AND rec.estado <> 'ANU'
					AND li.COD_ARTICU = 'REC'
				GROUP BY rec.cod_client,
						RAZON_SOCI,
						rec.COD_VENDED,
						rec.COD_CLASIF
						
						
				UNION ALL

				SELECT SUM(rec.unidades) AS nci,
					--min(fecha_emis) as fecha_primer_ingreso,
					rec.cod_client,
					cli.RAZON_SOCI,
					rec.COD_VENDED,
					rec.COD_CLASIF
				FROM isa_uy.[dbo].[GVA12] rec
				LEFT JOIN isa_uy.[dbo].[GVA14] cli ON rec.COD_CLIENT = cli.COD_CLIENT
				LEFT JOIN isa_uy.[dbo].[GVA53] li on rec.N_COMP = li.n_comp
				WHERE rec.t_comp = 'NCI'
					AND (rec.COD_CLASIF LIKE '%24' or rec.COD_CLASIF LIKE '%25')
					AND rec.estado <> 'ANU'
					AND li.COD_ARTICU = 'REC'
				GROUP BY rec.cod_client,
						RAZON_SOCI,
						rec.COD_VENDED,
						rec.COD_CLASIF
						
				) 
						b on a.COD_CLASIF = b.COD_CLASIF and a.COD_CLIENT = b.COD_CLIENT and a.COD_VENDED = b.COD_VENDED;

				CREATE TABLE #TempIpi1 (
					cod_tango VARCHAR(50),
					id_puerto_igo int
				);
				
				INSERT INTO #TempIpi1 (cod_tango, id_puerto_igo)
				SELECT DISTINCT cod_vended, id_puerto_igo
				FROM isa_puertos_igo 
				WHERE id_puerto_igo IS NOT NULL AND cod_vended IS NOT NULL;

	";
    $query->ejecuta($query_create);
	
	my $queryst = "";

	##Armo la query que trae todos los datos
	$queryst.="
				/****** Script para el comando SelectTopNRows de SSMS  ******/

				Select * from (
				SELECT io.Id,
					CASE WHEN [NominationNumber] IS NOT NULL THEN NominationNumber
							ELSE rec.COD_CLASIF
					END AS nominationNumber,
					[Vessel],
					[OperationStatus],
					[pppal],
					[Owner],
					[Charterer],
					io.Name AS nomType,
					[UserName],
					CASE WHEN [Port] IS NOT NULL THEN Port
						 WHEN ip.Name IS NOT NULL THEN ip.Name
						 WHEN ip2.Name IS NOT NULL THEN ip2.Name
						 ELSE ip3.Name 
					END AS Puerto,
					rec.COD_VENDED_rec,
					rec.COD_VENDED_nci,
					[idPort],
					" . $fechaaux->getSqlServerSelect('Fecha_Salida', 'Fecha_Salida') . ",
					nombre_estado_ult,
					DATEDIFF(day, [Fecha_Salida], GETDATE()) AS q_days,
					oc.id_operacion,
					oc.prof_ajustado,
					STUFF((SELECT ',' + CAST(op_inner.parada AS VARCHAR(10))
							FROM isa_operaciones_puertos op_inner
							JOIN isa_puertos_igo ipi_inner ON op_inner.id_puerto = ipi_inner.id_puerto_isa
							WHERE oc.id_operacion = op_inner.id_operacion
									AND io.idPort = ipi_inner.id_puerto_igo
							FOR XML PATH('')), 1, 1, '') AS parada_list,
					STUFF((SELECT ',' + QUOTENAME(ipi_inner.id_puerto_isa, '''')
							FROM isa_operaciones_puertos op_inner
							JOIN isa_puertos_igo ipi_inner ON op_inner.id_puerto = ipi_inner.id_puerto_isa
							WHERE oc.id_operacion = op_inner.id_operacion
									AND io.idPort = ipi_inner.id_puerto_igo
							FOR XML PATH('')), 1, 1, '') AS id_puerto_isa_list,
					rec.ingresos,
					rec.nci,
					" . $fechaaux->getSqlServerSelect('fecha_primer_ingreso', 'fecha_primer_ingreso') . ",
					rec.cod_client_rec,
					CASE WHEN rec.RAZON_SOCI_rec IS NOT NULL THEN rec.RAZON_SOCI_rec ELSE rec.RAZON_SOCI_nci END AS cliente_adelanto,
					--rec.RAZON_SOCI_nci AS cliente_nci,
					rec.desc_banco,
					rec.COD_CLASIF,
					ioe.id_estado
				FROM [isa].[dbo].[igo_operations] io
				LEFT JOIN isa_operaciones_cab oc ON io.NominationNumber = oc.nro_ext_operacion
				LEFT JOIN isa_operaciones_puertos op ON oc.id_operacion = op.id_operacion
				LEFT JOIN #TempIngresos rec ON io.NominationNumber = rec.COD_CLASIF
				AND 
				(
				(rec.cod_vended_rec IN (SELECT cod_tango FROM #TempIpi1 WHERE id_puerto_igo = io.idPort) or io.idPort is NULL)
				or
				(rec.cod_vended_nci IN (SELECT cod_tango FROM #TempIpi1 WHERE id_puerto_igo = io.idPort) or io.idPort is NULL)
				)
				LEFT JOIN #TempIpi1 ON #TempIpi1.id_puerto_igo = io.idPort AND (#TempIpi1.cod_tango = rec.COD_VENDED_rec or #TempIpi1.cod_tango = rec.COD_VENDED_nci)
				LEFT JOIN igo_ports ip ON ip.id = #TempIpi1.id_puerto_igo
				LEFT JOIN (select ioe.id_operacion, id_estado
							from [isa].[dbo].[isa_operaciones_evolucion] ioe
							join (select id_operacion, max(fecha) as fecha_ult
							from [isa].[dbo].[isa_operaciones_evolucion]
							group by id_operacion) me on ioe.id_operacion = me.id_operacion and ioe.fecha = me.fecha_ult) ioe on ioe.id_operacion = oc.id_operacion
				LEFT JOIN #TempIpi1 as ipi2 on ipi2.cod_tango = rec.cod_vended_rec
				LEFT JOIN igo_ports ip2 on ip2.id = ipi2.id_puerto_igo
				LEFT JOIN #TempIpi1 as ipi3 on ipi3.cod_tango = rec.cod_vended_nci
				LEFT JOIN igo_ports ip3 on ip3.id = ipi3.id_puerto_igo
				GROUP BY io.Id, nominationNumber, Vessel, OperationStatus, pppal, Owner, Charterer, io.Name, UserName, Port, idPort, Fecha_Salida, nombre_estado_ult, rec.ingresos, rec.nci, rec.fecha_primer_ingreso, rec.cod_client_rec, rec.RAZON_SOCI_rec, rec.RAZON_SOCI_nci, rec.COD_VENDED_rec, rec.cod_vended_nci, rec.desc_banco, rec.COD_CLASIF, oc.id_operacion, oc.prof_ajustado, ip.Name, ip2.Name, ip3.Name, ioe.id_estado
				
				
				UNION ALL
				
				SELECT io.Id,
					CASE WHEN io.NominationNumber IS NOT NULL THEN io.NominationNumber
							ELSE rec.COD_CLASIF
					END AS nominationNumber,
					case when io.Vessel is not null then io.Vessel else ios.Vessel end as Vessel,
					case when io.OperationStatus is not null then io.OperationStatus else ios.OperationStatus end as OperationStatus,
					case when io.pppal is not null then io.pppal else ios.pppal end as pppal,
					case when io.Owner is not null then io.Owner else ios.Owner end as Owner,
					case when io.Charterer is not null then io.Charterer else ios.Charterer end as Charterer,
					case when io.Name is not null then io.Name else ios.Name end as nomType,
					case when io.UserName is not null then io.UserName else ios.UserName end as UserName,
					CASE WHEN [Port] IS NOT NULL THEN Port
						 WHEN ip.Name IS NOT NULL THEN ip.Name
						 WHEN ip2.Name IS NOT NULL THEN ip2.Name
						 ELSE ip3.Name 
					END AS Puerto,
					rec.COD_VENDED_rec,
					rec.COD_VENDED_nci,
					[idPort],
					" . $fechaaux->getSqlServerSelect('Fecha_Salida', 'Fecha_Salida') . ",
					nombre_estado_ult,
					DATEDIFF(day, [Fecha_Salida], GETDATE()) AS q_days,
					oc.id_operacion,
					oc.prof_ajustado,
					STUFF((SELECT ',' + CAST(op_inner.parada AS VARCHAR(10))
							FROM isa_operaciones_puertos op_inner
							JOIN isa_puertos_igo ipi_inner ON op_inner.id_puerto = ipi_inner.id_puerto_isa
							WHERE oc.id_operacion = op_inner.id_operacion
									AND io.idPort = ipi_inner.id_puerto_igo
							FOR XML PATH('')), 1, 1, '') AS parada_list,
					STUFF((SELECT ',' + QUOTENAME(ipi_inner.id_puerto_isa, '''')
							FROM isa_operaciones_puertos op_inner
							JOIN isa_puertos_igo ipi_inner ON op_inner.id_puerto = ipi_inner.id_puerto_isa
							WHERE oc.id_operacion = op_inner.id_operacion
									AND io.idPort = ipi_inner.id_puerto_igo
							FOR XML PATH('')), 1, 1, '') AS id_puerto_isa_list,
					rec.ingresos,
					rec.nci,
					" . $fechaaux->getSqlServerSelect('fecha_primer_ingreso', 'fecha_primer_ingreso') . ",
					rec.cod_client_rec,
					CASE WHEN rec.RAZON_SOCI_rec IS NOT NULL THEN rec.RAZON_SOCI_rec ELSE rec.RAZON_SOCI_nci END AS cliente_adelanto,
					--rec.RAZON_SOCI_nci AS cliente_nci,
					rec.desc_banco,
					rec.COD_CLASIF,
					ioe.id_estado
				FROM [isa].[dbo].[igo_operations] io
				LEFT JOIN isa_operaciones_cab oc ON io.NominationNumber = oc.nro_ext_operacion
				LEFT JOIN isa_operaciones_puertos op ON oc.id_operacion = op.id_operacion
				RIGHT JOIN #TempIngresos rec ON io.NominationNumber = rec.COD_CLASIF 
				AND 
				(
				(rec.cod_vended_rec IN (SELECT cod_tango FROM #TempIpi1 WHERE id_puerto_igo = io.idPort) or io.idPort is NULL)
				or
				(rec.cod_vended_nci IN (SELECT cod_tango FROM #TempIpi1 WHERE id_puerto_igo = io.idPort) or io.idPort is NULL)
				)
				LEFT JOIN #TempIpi1 ON #TempIpi1.id_puerto_igo = io.idPort AND (#TempIpi1.cod_tango = rec.COD_VENDED_rec or #TempIpi1.cod_tango = rec.COD_VENDED_nci)  
				LEFT JOIN igo_ports ip ON ip.id = #TempIpi1.id_puerto_igo
				LEFT JOIN (select ioe.id_operacion, id_estado
							from [isa].[dbo].[isa_operaciones_evolucion] ioe
							join (select id_operacion, max(fecha) as fecha_ult
							from [isa].[dbo].[isa_operaciones_evolucion]
							group by id_operacion) me on ioe.id_operacion = me.id_operacion and ioe.fecha = me.fecha_ult) ioe on ioe.id_operacion = oc.id_operacion
				LEFT JOIN igo_operations_simplified ios on rec.COD_CLASIF = ios.nominationnumber
				LEFT JOIN #TempIpi1 as ipi2 on ipi2.cod_tango = rec.cod_vended_rec
				LEFT JOIN igo_ports ip2 on ip2.id = ipi2.id_puerto_igo
				LEFT JOIN #TempIpi1 as ipi3 on ipi3.cod_tango = rec.cod_vended_nci
				LEFT JOIN igo_ports ip3 on ip3.id = ipi3.id_puerto_igo
				WHERE io.NominationNumber IS NULL
				GROUP BY io.Id, io.nominationNumber, io.Vessel, ios.Vessel, io.OperationStatus, ios.OperationStatus, io.pppal, ios.pppal, io.Owner, ios.Owner, io.Charterer, ios.Charterer, io.Name, ios.Name, io.UserName, ios.UserName, Port, idPort, Fecha_Salida, nombre_estado_ult, rec.ingresos, rec.nci, rec.fecha_primer_ingreso, rec.cod_client_rec, rec.RAZON_SOCI_rec, rec.RAZON_SOCI_nci, rec.COD_VENDED_rec, rec.COD_VENDED_nci, rec.desc_banco, rec.COD_CLASIF, oc.id_operacion, oc.prof_ajustado, ip.Name, ip2.Name, ip3.Name, ioe.id_estado


				) t
				
				order by substring( nominationNumber, 5,2) + substring(nominationNumber, 1,4) DESC, ingresos asc, nci asc, Fecha_Salida, fecha_primer_ingreso 

				;

				
				";
					

    $Std::Config::debugging_digikol->ShowOnDebug('Query IGO : ' . $queryst . '  <br>');                             
    $query->querymultiple($queryst);
    my $arregloope	= $query->getfilas();		   
    my $cantope		= $query->getcantfilas();	
	
	my $query_drop = "
		DROP TABLE #TempIngresos;
		DROP TABLE #TempIpi1;
	";
    $query->ejecuta($query_drop);
	
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de operaciones : ' . $cantope . '  <br>');    

	my $x_ops			= 0; 
	my $arreglo_listado;
	my $x_ope_excel	= 0; 

	##Recorro los registros devueltos por la consulta
	for ($x_ops=0; $x_ops<$cantope; $x_ops++ )
	{
		
		my $inicial;
		my $ajustada;
		
		if ($arregloope->[$x_ops]{'parada_list'} ne ''){
			
		
			($inicial, $ajustada) = &getProformas($arregloope->[$x_ops]{'id_operacion'}, $arregloope->[$x_ops]{'parada_list'});
			
		}
		
		if ($arregloope->[$x_ops]{'prof_ajustado'} ne 'Y'){
			$ajustada = '';
		}
		
		$listado_html .= "<tr>\n";
		my $desc_cliente="";

		#==== Detalle de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'nominationNumber'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','buque_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'Vessel'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();










		
		#==== Detalle de la Columna ORIGINAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','AJ_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaNumero);
		$tag->setproperty('content',$inicial);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Detalle de la Columna AJ
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','INGRESOS_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaNumero);
		$tag->setproperty('content',$ajustada);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $numero;

		my $content_ingresos;
		if ($arregloope->[$x_ops]{'ingresos'} > 0.00)
		{
			$numero = Std::Numero->new($arregloope->[$x_ops]{'ingresos'});
			$content_ingresos = $numero->FormatoNumero('decimal');
		}
		
		#==== Detalle de la Columna INgresos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','ingresos_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$content_ingresos);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $numero;

		my $content_nci;
		if ($arregloope->[$x_ops]{'nci'} > 0.00)
		{
			$numero = Std::Numero->new($arregloope->[$x_ops]{'nci'});
			$content_nci = $numero->FormatoNumero('decimal');
		}
		
		#==== Detalle de la Columna NCI
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nci_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$content_nci);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Banco
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','banco_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'desc_banco'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Fecha Primer Ingreso
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','ClienteAdelanto_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'fecha_primer_ingreso'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $porcentaje;
		
		if ($ajustada ne '' and ($arregloope->[$x_ops]{'ingresos'} ne '' or $arregloope->[$x_ops]{'nci'} ne '') and $ajustada > 0){
			
			$porcentaje = ((($arregloope->[$x_ops]{'ingresos'} + $arregloope->[$x_ops]{'nci'})  * 100) / $ajustada);
		}
		
		if ($ajustada eq ''){
			
			if ($inicial ne '' and ($arregloope->[$x_ops]{'ingresos'} ne '' or $arregloope->[$x_ops]{'nci'} ne '') and $inicial > 0){
			
				$porcentaje = ((($arregloope->[$x_ops]{'ingresos'} + $arregloope->[$x_ops]{'nci'}) * 100) / $inicial);
			}
		}
		

		my $content_porcentaje;
		if ($porcentaje > 0.00)
		{
			$numero = Std::Numero->new($porcentaje);
			$content_porcentaje = $numero->FormatoNumero('decimal');
		}
		
		#==== Detalle de la Columna %
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','%_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaNumero);
		if ($content_porcentaje){
			$tag->setproperty('content',$content_porcentaje."%");
		}else{
			$tag->setproperty('content',$content_porcentaje);
		}
		my $atributos=undef;            
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $diferencia;
		
		if ($ajustada ne '' and ($arregloope->[$x_ops]{'ingresos'} ne '' or $arregloope->[$x_ops]{'nci'} ne '')){
			
			$diferencia = $ajustada - $content_ingresos - $content_nci;
			
		}elsif($ajustada eq '' and ($arregloope->[$x_ops]{'ingresos'} ne '' or $arregloope->[$x_ops]{'nci'} ne '') and $inicial ne ''){
			
			$diferencia = $inicial - $content_ingresos - $content_nci;

		}
		
		##my $content_diferencia;
		##if ($diferencia > 0.00)
		##{
		##	$numero = Std::Numero->new($diferencia);
		##	$content_diferencia = $numero->FormatoNumero('decimal');
		##}
		
		#==== Detalle de la Columna DIF
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','DIF_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaNumero);
		$tag->setproperty('content',$diferencia);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna ETS
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','ETS_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'Fecha_Salida'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna ESTADIO
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','ETS_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'nombre_estado_ult'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Q. DAYS
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','QDAYS_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaNumero);
		$tag->setproperty('content',$arregloope->[$x_ops]{'q_days'});
		my $atributos=undef;
		if ($arregloope->[$x_ops]{'q_days'} > 0){
			$atributos->{'style'}='color: red;';
		}
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		
		
		#==== Detalle de la Columna OPER
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','OPER_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'UserName'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();			
			
		#==== Detalle de la Columna PUERTO
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','PUERTO_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'Puerto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
					
		#==== Detalle de la Columna OPERATION STATUS
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','OPERATIONSTATUS_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'OperationStatus'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
							
		#==== Detalle de la Columna ESTADO ISA
		
		my $estado_isa;
		
		$estado_isa = &getDescEstadoOperacion($arregloope->[$x_ops]{'id_estado'});
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','OPERATIONSTATUS_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$estado_isa);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Princip. Cliente IGO
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','PrincipClienteIGO_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'pppal'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Owner IGO
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','OwnerIGO_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'Owner'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Charterer IGO
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','ChartererIGO_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'Charterer'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Cliente Adelanto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','ClienteAdelanto_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		$tag->setproperty('content',$arregloope->[$x_ops]{'cliente_adelanto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		###==== Detalle de la Columna Cliente nci
		##my $tag = Std::HTMLObject->new();	
		##$tag->setproperty('tipo','celda');
		##$tag->setproperty('name','Clientenci_'.$x_ops);
		##$tag->setproperty('clasecss',$Std::Theme::estiloCeldaResaltado);
		##$tag->setproperty('content',$arregloope->[$x_ops]{'cliente_nci'});
		##my $atributos=undef;
		##$tag->setproperty('atributos',$atributos);
		##$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna NomType
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','ORIGINAL_'.$x_ops);
		$tag->setproperty('clasecss',$Std::Theme::estiloCeldaNumero);
		$tag->setproperty('content',$arregloope->[$x_ops]{'nomType'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		# Agrego Datos al Arreglo

		if ( $forminput->param('salida') eq 'EX') {
			$arreglo_listado->[$x_ope_excel]{'NominationNumber'}	= $arregloope->[$x_ops]{'nominationNumber'};
			$arreglo_listado->[$x_ope_excel]{'Vessel'} 				= $arregloope->[$x_ops]{'Vessel'};
			$arreglo_listado->[$x_ope_excel]{'NomType'} 			= $arregloope->[$x_ops]{'nomType'};
			$arreglo_listado->[$x_ope_excel]{'original'}			= $inicial;
			$arreglo_listado->[$x_ope_excel]{'ajustada'}			= $ajustada;
			$arreglo_listado->[$x_ope_excel]{'ingresos'}			= $content_ingresos;
			$arreglo_listado->[$x_ope_excel]{'nci'}					= $content_nci;
			$arreglo_listado->[$x_ope_excel]{'desc_banco'}			= $arregloope->[$x_ops]{'desc_banco'};
			$arreglo_listado->[$x_ope_excel]{'porcentaje'}			= $content_porcentaje;
			$arreglo_listado->[$x_ope_excel]{'dif'}					= $diferencia;
			$arreglo_listado->[$x_ope_excel]{'fecha_salida'}		= $arregloope->[$x_ops]{'Fecha_Salida'};
			$arreglo_listado->[$x_ope_excel]{'nombre_estado_ult'}	= $arregloope->[$x_ops]{'nombre_estado_ult'};
			$arreglo_listado->[$x_ope_excel]{'q_days'}				= $arregloope->[$x_ops]{'q_days'};
			$arreglo_listado->[$x_ope_excel]{'UserName'}			= $arregloope->[$x_ops]{'UserName'};
			$arreglo_listado->[$x_ope_excel]{'Puerto'}				= $arregloope->[$x_ops]{'Puerto'};
			$arreglo_listado->[$x_ope_excel]{'OperationStatus'}		= $arregloope->[$x_ops]{'OperationStatus'};
			$arreglo_listado->[$x_ope_excel]{'estado_isa'}			= $estado_isa;
			$arreglo_listado->[$x_ope_excel]{'pppal'}				= $arregloope->[$x_ops]{'pppal'};
			$arreglo_listado->[$x_ope_excel]{'Owner'}				= $arregloope->[$x_ops]{'Owner'};
			$arreglo_listado->[$x_ope_excel]{'Charterer'}			= $arregloope->[$x_ops]{'Charterer'};
			$arreglo_listado->[$x_ope_excel]{'cliente_adelanto'}	= $arregloope->[$x_ops]{'cliente_adelanto'};
			##$arreglo_listado->[$x_ope_excel]{'cliente_nci'}			= $arregloope->[$x_ops]{'cliente_nci'};
			$arreglo_listado->[$x_ope_excel]{'fecha_primer_ingreso'}	= $arregloope->[$x_ops]{'fecha_primer_ingreso'};
			
			$x_ope_excel++;
			
		}
	
	} ## Fin del ciclo de los comprobantes por operacion 

	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	if ( $forminput->param('salida') eq 'EX'){
			
			$listado_html = imprimoExcelIgo($arreglo_listado, $x_ope_excel, $forminput->param('id_sucursal'));
			
	}else{   

		
		if ($cantope == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna  Nro. Operacion
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
 
            #==== Pie de la Columna NOMTYPE
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nomtype');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
    		#==== Pie de la Columna ORIGINAL
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_original');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna AJ
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_AJ');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		       
            #==== Pie de la Columna INGRESOS
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_INGRESOS');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();

            #==== Pie de la Columna NCI
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_NCI');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
						
			 #==== Pie de la Columna BANCO
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_BANCO');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
			#==== Pie de la Columna FECHA_PRIMER_INGRESO
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_fechaprimeringreso');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		
			
			#==== Pie de la Columna %
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_%');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();	

			#==== Pie de la Columna DIF
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_DIF');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna ETS
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_ETS');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna estadio
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_estadio');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna Q. DAYS
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_QDAYS');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna OPER
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_OPER');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna PUERTO
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_PUERTO');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna ESTADO IGO
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_ESTADOIGO');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna ESTADO ISA
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_ESTADOISA');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			#==== Pie de la Columna Princip. Cliente IGO
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_PrincipClienteIGO');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();	

			#==== Pie de la Columna OwnerIGO
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_OwnerIGO');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();	

			#==== Pie de la Columna ChartererIGO
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_ChartererIGO');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();	

			#==== Pie de la Columna ClienteAdelanto
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_ClienteAdelanto');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos); 
    		$listado_html.=$tag->gethtml();		

			
			#==== Pie de la Columna ClienteNCI
    		##my $tag = Std::HTMLObject->new();
    		##$tag->setproperty('tipo','celda');
    		##$tag->setproperty('name','fin_ClienteNCI');
    		##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		##$tag->setproperty('content','');
    		##my $atributos=undef;
    		##$tag->setproperty('atributos',$atributos); 
    		##$listado_html.=$tag->gethtml();		
	   
    	   $listado_html .= "</tr>\n";
    	 }	
    	 $listado_html .= "</table>\n";		
    	} 
		return $listado_html;
}


sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'  ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}


sub armoJavaScript{

	my $txt_java="";

	$txt_java .= "<SCRIPT>\n";
	$txt_java .= "  <!--\n";
	$txt_java .= "    function hideDate(x){\n";
#	$txt_java .= "      alert(x)\n";
	$txt_java .= "      if (x == 'BLIQ'){\n";
#	$txt_java .= "         alert('iguales a BLIQ')\n";
#	Fecha desde 
#	$txt_java .= "        var fecha_desde=document.lismovs.fecha_desde\n";
#	$txt_java .= "        var newObject = document.createElement('input');\n";
#	$txt_java .= "                           newObject.type = 'text';\n";
#	$txt_java .= "        if(fecha_desde.size)      newObject.size = fecha_desde.size;\n";
#	$txt_java .= "        if(fecha_desde.value)     newObject.value = fecha_desde.value;\n";
#	$txt_java .= "        if(fecha_desde.name)      newObject.name = fecha_desde.name;\n";
#	$txt_java .= "        if(fecha_desde.maxlength) newObject.maxlength = fecha_desde.maxlength;\n";
#	$txt_java .= "        if(fecha_desde.onKeyUp)   newObject.onKeyUp = fecha_desde.onKeyUp;\n";
#	$txt_java .= "        if(fecha_desde.id)        newObject.id = fecha_desde.id;\n";
#	$txt_java .= "        if(fecha_desde.className) newObject.className = fecha_desde.className;\n";
#	$txt_java .= "        fecha_desde.parentNode.replaceChild(newObject,fecha_desde);\n";

#	Fecha desde
	$txt_java .= "        fecha_desde=document.lismovs.fecha_desde\n";
	$txt_java .= "        fecha_desde.removeAttribute('disabled'); \n";
#	Fecha hasta
	$txt_java .= "        fecha_desde=document.lismovs.fecha_hasta\n";
	$txt_java .= "        fecha_desde.removeAttribute('disabled'); \n";

#	$txt_java .= "        return newObject;\n";
#	Fecha hasta
	$txt_java .= "      } else {\n";
#	Fecha desde
	$txt_java .= "        fecha_desde=document.lismovs.fecha_desde\n";
	$txt_java .= "        fecha_desde.setAttribute('disabled', 'disabled'); \n";
	$txt_java .= "        fecha_desde.setAttribute('value', ''); \n";
#	Fecha hasta
	$txt_java .= "        fecha_desde=document.lismovs.fecha_hasta\n";
	$txt_java .= "        fecha_desde.setAttribute('disabled', 'disabled'); \n";
	$txt_java .= "        fecha_desde.setAttribute('value', ''); \n";

	$txt_java .= "      }\n";
	$txt_java .= "    }\n";
	$txt_java .= "  //-->\n";
	$txt_java .= "</SCRIPT> \n";	
	
	return $txt_java;

}

sub armoEncabezadoTablaOperaciones() {
    
    my $listado_html   		= shift;
	my $tipo_lis_operaciones = shift;
    	
    #==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','NRO. OPERACION');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','VESSEL');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();










	
	#==== Header de la Columna ORIGINAL
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ORIGINAL');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','INICIAL');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna AJ
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_AJ');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','AJUSTADA');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


	#==== Header de la Columna INGRESOS
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_INGRESOS');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','INGRESOS');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna NCI
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_INGRESOS');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','NCI');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna CUENTA
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_CUENTA');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','CUENTA');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna fecha_primer_ingreso
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ClienteAdelanto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','PRIMER INGRESO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna %
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_%');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','%');
	my $atributos=undef;            
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	

	#==== Header de la Columna DIF
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_DIF');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','DIF');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna ETS
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ETS');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','FECHA ESTADIO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna ESTADIO
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ESTADIO');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','ESTADIO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Q. DAYS
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_QDAYS');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Q. DAYS');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();		

	#==== Header de la Columna OPER
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_OPER');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','OPER');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();			
		
	#==== Header de la Columna PUERTO
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_PUERTO');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','PUERTO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna OPERATION STATUS
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ESTADOIGO');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','ESTADO IGO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna ESTADO ISA
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ESTADOISA');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','ESTADO ISA');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Princip. Cliente IGO
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_PrincipClienteIGO');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','PRINCIPAL CLIENTE IGO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Owner IGO
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Owner IGO');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','OWNER IGO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Charterer IGO
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ChartererIGO');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','CHARTERER IGO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cliente Adelanto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ClienteAdelanto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','CLIENTE ADELANTO');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Cliente Nci
	##my $tag = Std::HTMLObject->new();	
	##$tag->setproperty('tipo','celda');
	##$tag->setproperty('name','tit_nci');
	##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	##$tag->setproperty('content','CLIENTE NCI');
	##my $atributos=undef;
	##$tag->setproperty('atributos',$atributos);
	##$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna NOMTYPE
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_FECHA');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nom Type');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    return $listado_html;
    
}

sub imprimoExcelIgo{	

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	my $id_sucursal		= shift;
	
    my $file_name = "OperacionesIgo" .  $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  Genero archivo excel..... ' . $cantoperaciones .  '<br>');
	
	open F_LOG, "> ../../log/OperacionesIgo.log ";
	
	# Creo los formatos de los campos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 0, 32);
		$worksheet->set_column(1, 1, 32);
		$worksheet->set_column(2, 2, 15);
	    $worksheet->set_column(3, 3, 15);
	    $worksheet->set_column(4, 4, 15);
	    $worksheet->set_column(5, 5, 15);
	    $worksheet->set_column(6, 6, 20);
	    $worksheet->set_column(7, 7, 15);
	    $worksheet->set_column(8, 8, 15);
	    $worksheet->set_column(9, 9, 20);
	    $worksheet->set_column(10, 10, 15);
	    $worksheet->set_column(11, 11, 20);
	    $worksheet->set_column(12, 12, 15);
	    $worksheet->set_column(13, 13, 15);
	    $worksheet->set_column(14, 14, 15);
	    $worksheet->set_column(15, 15, 15);
	    $worksheet->set_column(16, 16, 15);
	    $worksheet->set_column(17, 17, 50);
	    $worksheet->set_column(18, 18, 50);
	    $worksheet->set_column(19, 19, 50);
	    $worksheet->set_column(20, 20, 50);
	    $worksheet->set_column(21, 21, 30);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('left');
	    $f_price_head->set_num_format('#,##0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');
		
		# Create a format for the stock price
	    my $f_text_red = $workbook->add_format();
	    $f_text_red->set_size(12);
	    $f_text_red->set_align('left');
		$f_text_red->set_border(1);
		$f_text_red->set_border_color('black');
		$f_text_red->set_color('red');

		# Create a format for the stock price
	    my $formato_texto = $workbook->add_format();
		$formato_texto->set_bold();
	    $formato_texto->set_size(12);
	    $formato_texto->set_align('left');
		$formato_texto->set_border(1);
		$formato_texto->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$f_price->set_num_format('#,##0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 	# Create a format for the stock price
	    my $formato_price = $workbook->add_format();
		$formato_price->set_bold();
	    $formato_price->set_size(12);
	    $formato_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$formato_price->set_num_format('#,##0.00');
		$formato_price->set_border(1);
		$formato_price->set_border_color('black');
	
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		# Create a format for the stock price
	    my $f_date_head = $workbook->add_format();
	    $f_date_head->set_bold();
	    $f_date_head->set_size(12);
	    $f_date_head->set_align('left');
	    $f_date_head->set_num_format('dd.mm.yyyy');
		$f_date_head->set_border(2);
		$f_date_head->set_border_color('black');
		$f_date_head->set_bg_color('silver');
		
		# 
		my $f_percentage = $workbook->add_format();
		$f_percentage->set_size(12);
		$f_percentage->set_align('right');
		$f_percentage->set_num_format('0.00%'); # Establecer el formato como porcentaje
		$f_percentage->set_border(1);
		$f_percentage->set_border_color('black');
		
		## Inserto logo de ISA
		$worksheet->insert_image('A2', $Std::Config::unidad_disco . '/Servidor/isa/public_html/share/grafs/logo_sin_bordes.png',0,0,0,0.95);
		
		my $head_line = 1;

		
		
				
		$head_line = $head_line + 7;
		
		$worksheet->write($head_line, 0, 'NRO', 				$header);
		$worksheet->write($head_line, 1, 'VESSEL', 				$header);
	    $worksheet->write($head_line, 2, 'INICIAL', 			$header);
	    $worksheet->write($head_line, 3, 'AJUSTADA', 			$header);
		$worksheet->write($head_line, 4, 'INGRESOS',			$header);
		$worksheet->write($head_line, 5, 'NCI',					$header);
		$worksheet->write($head_line, 6, 'CUENTA', 				$header);
		$worksheet->write($head_line, 7, 'PRIMER INGRESO',		$header);
		$worksheet->write($head_line, 8, 'PORCENTAJE', 			$header);
		$worksheet->write($head_line, 9, 'DIFERENCIA', 			$header);
		$worksheet->write($head_line, 10, 'ETS', 				$header);
		$worksheet->write($head_line, 11, 'ESTADIO', 			$header);
		$worksheet->write($head_line, 12, 'Q DAYS', 			$header);
		$worksheet->write($head_line, 13, 'OPERADOR', 			$header);
		$worksheet->write($head_line, 14, 'PUERTO', 			$header);
		$worksheet->write($head_line, 15, 'ESTADO IGO', 		$header);
		$worksheet->write($head_line, 16, 'ESTADO ISA', 		$header);
		$worksheet->write($head_line, 17, 'PRINCIPAL CLIENTE', 	$header);
		$worksheet->write($head_line, 18, 'OWNER IGO', 			$header);
		$worksheet->write($head_line, 19, 'CHARTERER IGO', 		$header);
		$worksheet->write($head_line, 20, 'CLIENTE ADELANTO',	$header);
	    $worksheet->write($head_line, 21, 'NOM TYPE', 			$header);


		
		my $rec_line = $head_line + 1;	
		for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
		{
			# Armo Linea
			$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'NominationNumber'},	$formato_texto);
			$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'Vessel'}, 			$formato_texto);
			$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'original'}, 		$f_price);
			$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'ajustada'}, 		$f_price);
			$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'ingresos'}, 		$f_price);
			$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'nci'}, 		$f_price);
			$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'desc_banco'}, 		$f_text);
			$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'fecha_primer_ingreso'},$f_date);
			if ($arreglo_listado->[$x_operaciones]{'porcentaje'}){
				$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'porcentaje'}/100, $f_percentage);
			}else{
				$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'porcentaje'}, $f_text);
			}
			
			
			$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'dif'}, 				$f_price);
			$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'fecha_salida'},  	$f_date);
			$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'nombre_estado_ult'},  	$f_text);
			if ($arreglo_listado->[$x_operaciones]{'q_days'} <= 0){
				$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'q_days'},  		$f_text);
			}else{
				$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'q_days'},  		$f_text_red);
			}
			$worksheet->write($rec_line, 13, $arreglo_listado->[$x_operaciones]{'UserName'},  		$f_text);
			$worksheet->write($rec_line, 14, $arreglo_listado->[$x_operaciones]{'Puerto'},  		$f_text);
			$worksheet->write($rec_line, 15, $arreglo_listado->[$x_operaciones]{'OperationStatus'}, $f_text);
			$worksheet->write($rec_line, 16, $arreglo_listado->[$x_operaciones]{'estado_isa'}, 		$f_text);
			$worksheet->write($rec_line, 17, $arreglo_listado->[$x_operaciones]{'pppal'},  			$f_text);
			$worksheet->write($rec_line, 18, $arreglo_listado->[$x_operaciones]{'Owner'},  			$f_text);
			$worksheet->write($rec_line, 19, $arreglo_listado->[$x_operaciones]{'Charterer'},  		$f_text);
			$worksheet->write($rec_line, 20, $arreglo_listado->[$x_operaciones]{'cliente_adelanto'},$f_text);
			$worksheet->write($rec_line, 21, $arreglo_listado->[$x_operaciones]{'NomType'},		 	$f_text);

			
		
			$rec_line += 1;
		} # Fin del detalle de OPERACIONES
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
		print F_LOG "============================================================================================\n"; 
		print F_LOG "Fin imprimoExcelIgo \n"; 
		print F_LOG "============================================================================================\n"; 
		close F_LOG;
		return $file_name;
} # Fin Funcion  OPERACIONES
 
 
sub getProformas()
{
	my $id_operacion	= shift;
	my $paradas			= shift;

		my $querytxt="";
    	$querytxt.=" SELECT sum(precio_total_cotiz) as precio_cotiz, sum(precio_total_real) as precio_real";
	    $querytxt.=" FROM  isa_operaciones_items ";
    	$querytxt.="	WHERE id_operacion 	= " . $id_operacion;
    	$querytxt.="	AND   parada 		in (" . $paradas.")";
		$querytxt.=" GROUP BY id_operacion,parada " ;
		
		$Std::Config::debugging_digikol->ShowOnDebug('query de precios ' . $querytxt . " --- "  . '<br>');
		my $query		= Std::Query->new($conexionbd->conexion());
		my $precios     =$query->queryrecord($querytxt);
		
		return  ($precios->{'precio_cotiz'},$precios->{'precio_real'});
}


sub getDescEstadoOperacion {
	my $id_estado = shift;

	my $desc_estado = "Estado Desconocido";

	if    ( $id_estado eq 'BO' ) { $desc_estado = "Cotizando"; }
	elsif ( $id_estado eq 'PR' ) { $desc_estado = "Proformada"; }
	elsif ( $id_estado eq 'NO' ) { $desc_estado = "Nominada"; }
	elsif ( $id_estado eq 'OC' ) { $desc_estado = "OC Emitidas"; }
	elsif ( $id_estado eq 'DE' ) { $desc_estado = "Descartada"; }
	elsif ( $id_estado eq 'CU' ) { $desc_estado = "En Curso"; }
	elsif ( $id_estado eq 'CE' ) { $desc_estado = "Cerrada"; }
	elsif ( $id_estado eq 'SB' ) { $desc_estado = "Submitted"; }

	return $desc_estado;
}

1;